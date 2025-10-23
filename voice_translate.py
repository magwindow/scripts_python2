import pyttsx3
import speech_recognition as sr
from translate import Translator


translator = Translator(from_lang='ru', to_lang='en')

def talk(text):
    print(text)
    engine = pyttsx3.init()
    engine.setProperty('rate', 180)
    engine.say(text)
    engine.runAndWait()
    engine.stop()
    
    
def translate(text):
    translated_text = translator.translate(text)
    talk(translated_text)
    

def command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print('Скажите что-нибудь: ')
        r.pause_threshold = 1
        r.adjust_for_ambient_noise(source, duration=1)
        audio = r.listen(source)
        
        try:
            recognized_text = r.recognize_google(audio, language='ru-RU')
            print('Вы сказали: {}'.format(recognized_text))
        except sr.UnknownValueError:
            print('Что-то пошло не так')
            talk('Повторите еще раз')
            recognized_text = command()
        return recognized_text

while True:
    translate(command())



