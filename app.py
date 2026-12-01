import os
import logging
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from config import config
from models import User, LocationPing, init_db
from services import QRService, UserService, LocationService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def create_app(config_name=None):
    """Application factory pattern."""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Ensure QR folder exists
    app.config['QR_FOLDER'].mkdir(parents=True, exist_ok=True)

    # Initialize database
    init_db()

    # Initialize services
    qr_service = QRService(app.config['QR_FOLDER'])
    user_service = UserService()
    location_service = LocationService()

    # --- Routes ---

    @app.route('/')
    def home():
        """Landing page."""
        return render_template('Landing_Page.html')

    @app.route('/onboarding.html')
    def onboarding():
        """Onboarding form page."""
        return render_template('onboarding.html')

    @app.route('/generate_qr', methods=['POST'])
    def generate_qr():
        """Generate QR code for a new user."""
        try:
            name = request.form.get('name', '').strip()
            phone = request.form.get('phone', '').strip()
            whatsapp = request.form.get('whatsapp', '').strip()

            # Validation
            if not name:
                flash('الاسم مطلوب', 'error')
                return redirect(url_for('onboarding'))

            if not phone or not user_service.validate_phone(phone):
                flash('رقم التليفون غير صحيح', 'error')
                return redirect(url_for('onboarding'))

            if not whatsapp or not user_service.validate_phone(whatsapp):
                flash('رقم الواتساب غير صحيح', 'error')
                return redirect(url_for('onboarding'))

            hide_number = request.form.get('hide_number') == 'on'
            enable_location = request.form.get('enable_location') == 'on'

            # Create user
            user = user_service.create_user(name, phone, whatsapp, hide_number, enable_location)

            # Generate QR code
            base_url = request.host_url
            qr_service.generate_qr(user.user_id, base_url)

            return render_template('success.html', name=user.name)

        except Exception as e:
            logger.error(f"Error generating QR: {e}")
            flash('حدث خطأ أثناء إنشاء الكود. يرجى المحاولة مرة أخرى.', 'error')
            return redirect(url_for('onboarding'))

    @app.route('/finder/<user_id>')
    def finder(user_id):
        """Finder page - when someone scans the QR code."""
        user = user_service.get_user_by_id(user_id)

        if not user:
            return render_template('error.html', message="هذا الـ QR Code غير صالح أو تم حذفه."), 404

        return render_template('Finder_Page.html',
                               owner_name=user.name,
                               owner_phone=user.phone,
                               owner_whatsapp=user.whatsapp,
                               hide_number=user.hide_number,
                               enable_location=user.enable_location,
                               owner_id=user.user_id)

    @app.route('/send_whatsapp_alert', methods=['POST'])
    def send_whatsapp_alert():
        """Handle secure message from finder when number is hidden."""
        try:
            owner_id = request.form.get('owner_id')
            finder_phone = request.form.get('finder_phone', '').strip()
            finder_message = request.form.get('finder_message', '').strip()

            user = user_service.get_user_by_id(owner_id)
            if not user:
                return render_template('error.html', message="المستخدم غير موجود"), 404

            # Save location ping with message
            location_service.save_location_ping(
                user_id=owner_id,
                latitude=0,
                longitude=0,
                finder_phone=finder_phone,
                finder_message=finder_message
            )

            # TODO: Integrate with WhatsApp Business API to send actual message
            return render_template('message_sent.html',
                                   owner_name=user.name,
                                   finder_phone=finder_phone)

        except Exception as e:
            logger.error(f"Error sending WhatsApp alert: {e}")
            return render_template('error.html', message="حدث خطأ في إرسال الرسالة"), 500

    @app.route('/ping_location', methods=['POST'])
    def ping_location():
        """Receive location ping from finder."""
        try:
            data = request.get_json()
            if not data:
                return jsonify({'error': 'Invalid request'}), 400

            user_id = data.get('user_id')
            latitude = data.get('latitude')
            longitude = data.get('longitude')

            if not user_id or latitude is None or longitude is None:
                return jsonify({'error': 'Missing required fields'}), 400

            user = user_service.get_user_by_id(user_id)
            if not user:
                return jsonify({'error': 'User not found'}), 404

            location_service.save_location_ping(
                user_id=user_id,
                latitude=latitude,
                longitude=longitude
            )

            return jsonify({'status': 'success', 'message': 'Location saved'})

        except Exception as e:
            logger.error(f"Error saving location: {e}")
            return jsonify({'error': 'Internal server error'}), 500

    @app.route('/admin')
    def admin_panel():
        """Admin dashboard."""
        users = user_service.get_all_users()
        pending_count = sum(1 for u in users if not u.is_completed)
        completed_count = sum(1 for u in users if u.is_completed)
        return render_template('admin.html', orders=users, pending_count=pending_count, completed_count=completed_count)

    @app.route('/toggle_complete/<int:order_id>')
    def toggle_complete(order_id):
        """Toggle order completion status."""
        user_service.toggle_complete(order_id)
        return redirect(url_for('admin_panel'))

    @app.route('/delete_order/<int:order_id>')
    def delete_order(order_id):
        """Delete order and associated QR code."""
        user = user_service.get_user_by_db_id(order_id)
        if user:
            qr_service.delete_qr(user.user_id)
            user_service.delete_user(order_id)
        return redirect(url_for('admin_panel'))

    @app.route('/health')
    def health_check():
        """Health check endpoint for monitoring."""
        return jsonify({'status': 'healthy', 'service': 'smart-tags'})

    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return render_template('error.html', message="الصفحة غير موجودة"), 404

    @app.errorhandler(500)
    def internal_error(e):
        logger.error(f"Internal server error: {e}")
        return render_template('error.html', message="حدث خطأ في الخادم"), 500

    return app


if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)