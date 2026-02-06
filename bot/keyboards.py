from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

setting_buttons = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Интервал", callback_data="set_interval")]
])

video_quality_buttons = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="144p", callback_data="set_quality_144p"),
     InlineKeyboardButton(text="360p", callback_data="set_quality_360p")],
    [InlineKeyboardButton(text="720p", callback_data="set_quality_720p"),
     InlineKeyboardButton(text="1024p", callback_data="set_quality_1024p")]
])