import discord
from discord.ext import commands
import os, random
import requests
from model import get_class
import pyttsx3  # Biblioteca para síntesis de voz
from googletrans import Translator

# Inicializar el sintetizador de voz
engine = pyttsx3.init()  # Crear un objeto para la síntesis de voz
# Inicializar el objeto del bot
intents = discord.Intents.default()  # Configurar permisos para el bot
intents.message_content = True  # Habilitar la capacidad de leer el contenido de los mensajes
bot = commands.Bot(command_prefix="!", intents=intents)  # Crear un bot con el prefijo de comando especificado
translator = Translator()
# Función para obtener el clima a través de la API wttr.in
def get_weather(city: str) -> str:
    """
    Obtiene datos del clima para la ciudad especificada.
    
    Parámetros:
        city (str): Nombre de la ciudad

    Retorna:
        str: Información del clima o mensaje de error
    """
    base_url = f"https://wttr.in/{city}?format=%C+%t"  # URL de solicitud con formato (descripción y temperatura)
    response = requests.get(base_url)  # Realizar una solicitud GET a la API
    if response.status_code == 200:  # Si la solicitud es exitosa (código 200)
        return response.text.strip()  # Retornar la respuesta en texto sin espacios extra
    else:
        return "No se pudo obtener la información del clima. Por favor, inténtalo más tarde."  # Retornar el mensaje de error

# Función para la síntesis de voz
def speak(text: str):
    """
    Convierte el texto en voz usando pyttsx3.

    Parámetros:
        text (str): Texto a vocalizar
    """
    voices = engine.getProperty('voices')
    for voice in voices:
        print(f"Voice ID: {voice.id}, Name: {voice.name}, Languages: {voice.languages}")
    engine.getProperty("rate")  # getting details of current speaking rate
    engine.setProperty("rate", 150)  # setting up new voice rate
    engine.say(text)  # Pasar el texto para la síntesis
    engine.runAndWait()  # Ejecutar la síntesis de voz y esperar a que termine

@bot.event
async def on_ready():
    print(f'We have logged in as {bot.user}')

@bot.command()
async def hello(ctx):
    """Prints a hello message."""
    await ctx.send(f'Hola, soy un bot {bot.user}!')

@bot.command("roll")
async def roll(ctx, dice: str):
    """Rolls a dice in NdN format."""
    try:
        rolls, limit = map(int, dice.split('d'))
    except Exception:
        await ctx.send('Format has to be in NdN!')
        return

    result = ', '.join(str(random.randint(1, limit)) for r in range(rolls))
    await ctx.send(result)


@bot.command()
async def joined(ctx, member: discord.Member):
    """Says when a member joined."""
    await ctx.send(f'{member.name} joined {discord.utils.format_dt(member.joined_at)}')

@bot.command("heh")
async def heh(ctx, count_heh = 5):
    """Prints the syllable 'he' multiplied by the desired amount of times."""
    await ctx.send("he" * count_heh)

def get_duck_image_url():    
    url = 'https://randomfox.ca/floof'
    res = requests.get(url)
    data = res.json()
    return data['image']

@bot.command('duck')
async def duck(ctx):
    """Prints an url to a fox image"""
    image_url = get_duck_image_url()
    await ctx.send(image_url)

@bot.command("info")
async def info(ctx):
    """Shows a bit of info regarding the bot (not the same as help command)"""
    await ctx.send("Sample Discord bot running in Python 3.9, created by Legofan123e. Any comands that include voice currently speak in Spanish")

@bot.command()
async def img(ctx):
    """Makes a folder to store images and uses a GTM model to classify the object in them"""
    # Crear carpeta si no existe
    if not os.path.exists("./img"):
        os.makedirs("./img")
    
    for attachment in ctx.message.attachments:
        file_name = attachment.filename
        file_url = attachment.url
        await attachment.save(f"./img/{file_name}")
        await ctx.send(f"Guarda la imagen en ./img/{file_url}")
        
        class_name, confidence_score = get_class(
            model_path="./keras_model.h5", 
            labels_path="./labels.txt", 
            image_path=f"./img/{file_name}"
        )
        response_message = f"**Predicción:** {class_name}\n**Confianza:** {confidence_score:.2f}"
        await ctx.send(response_message)
        return
    
    await ctx.send("You forgot to upload the image :(")

def get_fact() -> str:
    """
    Obtiene un dato curioso al azar.
    
    Parámetros:
        city (str): Nombre de la ciudad

    Retorna:
        str: Información del clima o mensaje de error
    """
    base_url = "https://uselessfacts.jsph.pl/api/v2/facts/random?language=en"  # URL de solicitud con formato (descripción y temperatura)
    response = requests.get(base_url)  # Realizar una solicitud GET a la API
    if response.status_code == 200:
        data = response.json()
        fact_en = data.get("text", "No se pudo obtener el dato.")

        try:
            # Traducir al español
            fact_es = translator.translate(fact_en, src="en", dest="es").text
            return fact_es
        except Exception as e:
            return f"No se pudo traducir el dato. Original: {fact_en}"

    else:
        return "No se pudo obtener la información. Por favor, inténtalo más tarde."


@bot.command('fact')
async def fact(ctx):
    """Gives you a very useful fact that definitively will be useful in the long run! I'm kidding. Spits out a random fact about anything"""
    result = get_fact()
    await ctx.send(f"Aquí tienes un datazo: {result}")
    speak(result)
# Comando para obtener el clima
@bot.command()
async def weather(ctx, *, city: str):
    """
    Comando para obtener información del clima y vocalizarla.

    Parámetros:
        ctx: Contexto del comando (información sobre la ejecución del comando)
        city (str): Nombre de la ciudad
    """
    weather_info = get_weather(city)  # Obtener los datos del clima para la ciudad especificada
    await ctx.send(f"Clima en {city}: {weather_info}")  # Enviar la información del clima al canal de Discord
    speak(weather_info)  # Vocalizar la información obtenida
bot.run("token")
