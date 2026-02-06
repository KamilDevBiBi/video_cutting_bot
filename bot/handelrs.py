import moviepy
import yt_dlp
from zipfile import ZipFile
import os

from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, ContentType, FSInputFile, CallbackQuery
from aiogram.enums import ParseMode

from bot.keyboards import *

router = Router()

class SettingForm(StatesGroup):
    start_time = State()
    clip_duration = State()
    gap_time = State()

@router.message(CommandStart())
async def greeting(message: Message):
    await message.answer(
        "Привет! Я помогу тебе нарезать видео по фрагментам\n"
        "Отправь мне видео и я в ответ пришлю его часть или части в зависимости оттого,"
        "что тебе нужно\n"
        "Настроить условия нарезки видео можно по комманде /settings"
    )


@router.message(Command("settings"))
async def show_settings_mune(message: Message):
    await message.answer(
        "Выбери формы нарезки видео:\n"
        "*Интервал* \\- от x секунд до y секунд с пропуском n секунд",
        reply_markup=setting_buttons, parse_mode=ParseMode.MARKDOWN_V2
    )

@router.message(Command("video_quality"))
async def set_video_quality(message: Message):
    await message.answer("Выбери качество видео, с которым хочешь его скачать", reply_markup=video_quality_buttons)


@router.callback_query(F.data.startswith("set_quality_"))
async def set_quality(callback: CallbackQuery):
    user_quality = callback.data.split("_")[2]

    await callback.message.answer(f"Качество скачивания видео - {user_quality} 👌")


@router.message(F.content_type == ContentType.VIDEO)
async def get_video_by_file(message: Message):
    progress_message = await message.answer("Приступаю к обработке...")

    file_id = message.video.file_id
    video = await message.bot.get_file(file_id)

    await cut_video(video.file_path, progress_message)


@router.message(F.content_type == ContentType.TEXT)
async def get_video_from_url(message: Message):
    try:
        progress_message = await message.answer("Загружаю видео с сайта...")

        url = message.text
        ydl_opts = {
            "format": "18",
            "outtmpl": 'temp/%(title)s.%(ext)s',
            "retries": 10,
            "ignoreerrors": True,
            "quiet": False
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True) # получаем видео
            filename = ydl.prepare_filename(info) # скачиваем его и переносим в проект

        await cut_video(filename, progress_message) # нарезка видео
        await message.answer_document(FSInputFile("clips.rar")) # отправляем зип-файл с клипами

        os.remove(filename) # удаляем файл видео

    except Exception as E:
        await message.answer("Не удалось загрузить видео, попробуйте снова")


async def cut_video(video_file, progress_message: Message):
    with ZipFile("clips.rar", 'w') as f:
        await progress_message.edit_text("Скачиваю видео...")
        video = moviepy.VideoFileClip(video_file)

        for start in range(0, int(video.duration) - 5, 10):
            await progress_message.edit_text(f"Обрабатываю с {start} по {start + 5} секунду")

            clip = video.subclipped(start, start + 5)

            res_file_name = f"parts/trimmed_video_{start}-{start + 5}.mp4"
            clip.write_videofile(res_file_name)
            f.write(res_file_name)
            os.remove(res_file_name)

    await progress_message.edit_text("Готово! Отправляю тебе zip-файл с готовыми клипами...")
    video.close() # В конце обязательно закрываем соединение с видео
