import os
import uuid
import qrcode
import logging
from pathlib import Path
from models import User, LocationPing

logger = logging.getLogger(__name__)


class QRService:
    def __init__(self, qr_folder: Path):
        self.qr_folder = Path(qr_folder)
        self.qr_folder.mkdir(parents=True, exist_ok=True)

    def generate_qr(self, user_id: str, base_url: str) -> str:
        """Generate QR code and return the image filename."""
        finder_link = f"{base_url}finder/{user_id}"
        qr = qrcode.make(finder_link)
        image_name = f"{user_id}.png"
        image_path = self.qr_folder / image_name
        qr.save(image_path)
        logger.info(f"Generated QR code for user {user_id} at {image_path}")
        return image_name

    def delete_qr(self, user_id: str) -> bool:
        """Delete QR code image file."""
        image_path = self.qr_folder / f"{user_id}.png"
        if image_path.exists():
            image_path.unlink()
            logger.info(f"Deleted QR code for user {user_id}")
            return True
        return False


class UserService:
    @staticmethod
    def normalize_whatsapp(whatsapp: str) -> str:
        """Normalize WhatsApp number to international format."""
        whatsapp = whatsapp.replace(' ', '').replace('+', '')
        if whatsapp.startswith('0'):
            whatsapp = '20' + whatsapp[1:]
        elif not whatsapp.startswith('20'):
            whatsapp = '20' + whatsapp
        return whatsapp

    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Basic phone number validation."""
        cleaned = phone.replace(' ', '').replace('+', '').replace('-', '')
        return cleaned.isdigit() and len(cleaned) >= 10

    def create_user(self, name: str, phone: str, whatsapp: str, hide_number: bool, enable_location: bool) -> User:
        """Create a new user with QR code."""
        user_id = uuid.uuid4().hex[:8]
        whatsapp = self.normalize_whatsapp(whatsapp)

        user = User.create(
            user_id=user_id,
            name=name.strip(),
            phone=phone.strip(),
            whatsapp=whatsapp,
            hide_number=hide_number,
            enable_location=enable_location
        )

        logger.info(f"Created user {user_id}: {name}")
        return user

    def get_user_by_id(self, user_id: str) -> User:
        """Get user by user_id."""
        return User.get_by_user_id(user_id)

    def get_user_by_db_id(self, db_id: int) -> User:
        """Get user by database ID."""
        return User.get_by_id(db_id)

    def get_all_users(self):
        """Get all users ordered by completion status and date."""
        return User.get_all()

    def toggle_complete(self, db_id: int) -> User:
        """Toggle completion status."""
        user = self.get_user_by_db_id(db_id)
        if user:
            user.toggle_complete()
            logger.info(f"Toggled completion for user {user.user_id} to {user.is_completed}")
        return user

    def delete_user(self, db_id: int) -> bool:
        """Delete user and associated data."""
        user = self.get_user_by_db_id(db_id)
        if user:
            user_id = user.user_id
            user.delete()
            logger.info(f"Deleted user {user_id}")
            return True
        return False


class LocationService:
    @staticmethod
    def save_location_ping(user_id: str, latitude: float, longitude: float, finder_phone: str = None, finder_message: str = None):
        """Save a location ping from a finder."""
        LocationPing.create(
            user_id=user_id,
            latitude=latitude,
            longitude=longitude,
            finder_phone=finder_phone,
            finder_message=finder_message
        )
        logger.info(f"Saved location ping for user {user_id}: {latitude}, {longitude}")