import asyncio
import logging
import sys
from os import getenv
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, html
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.filters import Command
from groq import Groq

load_dotenv()
GROQ_API_KEY = getenv("GROQ_API_KEY")
TELEGRAM_BOT_TOKEN = getenv("TELEGRAM_BOT_TOKEN")
client = Groq(api_key = GROQ_API_KEY )


class Reference:
    '''A class to store previously from lmmaapi .'''
    
    def __init__(self)-> None:
        self.response = ""
        

refernce = Reference()

model_name = "llama-3.1-8b-instant"
dp = Dispatcher()

def clear_past():
    '''A function to clear the past conversation.'''
    refernce.response = ""


@dp.message(Command("clear"))
async def clear_handler(message: Message) -> None:
    '''A handler to clear the past conversation.'''
    clear_past()
    await message.answer("Cleared the past conversation.")
    
    

@dp.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    """
    This handler receives messages with `/start` command
    """
    await message.answer(f"Hello, {html.quote(message.from_user.first_name)}! I am Echo Bot. I will repeat any message you send me.")

@dp.message(Command("help"))
async def help_handler(message: Message) -> None:
    
    help_text = """
    Hi! I am Telegram bot created by AL AMEN! I can help you with the following commands:
    /start - Start the bot and receive a welcome message.
    /help - Show this help message.
    /clear - Clear the past conversation.
    I hope this help. ) 
     """
    await message.answer(help_text)
    
    

@dp.message()
async def Telegram_handler(message: Message) -> None:
    '''
    A handler to handle the messages from Telegram and send them to lmmaapi and return the response to Telegram.
    '''
    print(f"Received message: {message.text}")
    response =  client.chat.completions.create(
        
        model=model_name, 
        messages=[
            {"role": "system", "content": refernce.response},
            {"role": "user", "content": message.text}
            ]
    )
    refernce.response = response.choices[0].message.content
    print(f"Response from lmmaapi: {refernce.response}")
    await message.answer(text = refernce.response, parse_mode = None)
    


async def main() -> None:
    # Initialize Bot instance with default bot properties which will be passed to all API calls
    bot = Bot(token=TELEGRAM_BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))

    # And the run events dispatching
    await dp.start_polling(bot)
    
    

    
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())