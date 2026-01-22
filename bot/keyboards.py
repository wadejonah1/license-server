from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


class Keyboards:
    """Bot inline keyboards."""

    @staticmethod
    def main_menu() -> InlineKeyboardMarkup:
        """Main menu keyboard."""
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(text="Check Status", callback_data="status"),
                    InlineKeyboardButton(text="Help", callback_data="help"),
                ]
            ]
        )

    @staticmethod
    def back_to_menu() -> InlineKeyboardMarkup:
        """Back to menu keyboard."""
        return InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text="Back to Menu", callback_data="menu")]
            ]
        )
