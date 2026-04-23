"""
WARNING:

Please make sure you install the bot with `pip install -e .` in order to get all the dependencies
on your Python environment.

Also, if you are using PyCharm or another IDE, make sure that you use the SAME Python interpreter
as your IDE.

If you get an error like:
```
ModuleNotFoundError: No module named 'botcity'
```

This means that you are likely using a different Python interpreter than the one used to install the bot.
To fix this, you can either:
- Use the same interpreter as your IDE and install your bot with `pip install --upgrade -r requirements.txt`
- Use the same interpreter as the one used to install the bot (`pip install --upgrade -r requirements.txt`)

Please refer to the documentation for more information at https://documentation.botcity.dev/
"""

# Import for the Desktop Bot
from botcity.core import DesktopBot, Backend

# Import for integration with BotCity Maestro SDK
from botcity.maestro import *
from time import sleep
# Disable errors if we are not connected to Maestro
BotMaestroSDK.RAISE_NOT_CONNECTED = False

import os
from dotenv import load_dotenv
import pywinauto
import psutil
import win32gui
import win32con


load_dotenv()

APP_PATH = os.getenv("appPath")


#================================================================================

def garantir_app_aberto(bot, app_path, window_title):
    """Verifica se o SycoDrive está aberto e focado. Retorna a instância do app."""
    while True:
        try:
            print("Verificando conexão com SycoDrive...")

            hwnd = win32gui.FindWindow(None, window_title)
            if hwnd:
                # Restaura se estiver minimizada
                win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
                # Traz para frente
                win32gui.SetForegroundWindow(hwnd)



            app = bot.connect_to_app(
                backend=Backend.UIA,
                path=app_path,
                timeout=2000, # Timeout menor para ser mais responsivo
                title="SycoDrive v1.9.7"
            )

            main_window = app.top_window()



            #main_window.set_focus()
            return app, main_window
        except Exception:
            print("SycoDrive não encontrado. Tentando abrir/reabrir...")
            bot.execute(file_path=app_path)
            sleep(5) # Tempo para o app carregar os componentes internos

def mapear_elementos(bot, main_window):
    """Localiza todos os campos de uma vez para evitar buscas repetitivas no loop."""
    print("Mapeando elementos da interface...")
    
    # Se o botão Diagnosis for necessário para exibir os campos:
    try:
        diagnosis = bot.find_app_element(from_parent_window=main_window, title="DIAGNOSIS", control_type="CheckBox")
        if diagnosis and not diagnosis.get_toggle_state(): # Garante que está marcado
            diagnosis.click_input()
    except:
        pass

    elementos = {
        "peak": main_window.child_window(title="PeakCurrent", control_type="Spinner"),
        "motor_curr": main_window.child_window(title="MotorCurrent", control_type="Spinner"),
        "freq": main_window.child_window(title="RatedFrequency", control_type="Spinner"),
        "voltage": main_window.child_window(title="MotorVoltage", control_type="Spinner"),
        "dc_link": main_window.child_window(title="DCLinkVoltage", control_type="Spinner"),
        "power": main_window.child_window(title="ActivePower", control_type="Spinner"),
        "actual_freq": main_window.child_window(title="ActualFrequency", control_type="Spinner")
    }
    return elementos

#================================================================================




def run_monitor(app_path):
    # Runner passes the server url, the id of the task being executed,
    # the access token and the parameters that this task receives (when applicable).
    maestro = BotMaestroSDK.from_sys_args()
    ## Fetch the BotExecution with details from the task, including parameters
    execution = maestro.get_execution()

    print(f"Task ID is: {execution.task_id}")
    print(f"Task Parameters are: {execution.parameters}")

    bot = DesktopBot()

    app_sysco, main_window = garantir_app_aberto(bot, app_path, "SycoDrive v1.9.7")
    elementos = mapear_elementos(bot, main_window)


    while True:
        try:
            # Captura de dados (Rápida)
            pico = elementos["peak"].iface_value.CurrentValue
            motor = elementos["motor_curr"].iface_value.CurrentValue
            freq_atual = elementos["actual_freq"].iface_value.CurrentValue
            volts = elementos["voltage"].iface_value.CurrentValue
            dcLink = elementos["dc_link"].iface_value.CurrentValue
            power = elementos["power"].iface_value.CurrentValue
            freq = elementos["actual_freq"].iface_value.CurrentValue
            
            print(f"Corrente de Pico: {pico} A \n| Corrente do Motor: {motor} A |\n Frequência nominal: {freq_atual} Hz")
            print(f"Tensão do motor: {volts} V |\n Tensão DC: {dcLink} |\n Potência Ativa {power} VAr")
            print(f"Frequência atual {freq} Hz")
            print("===========================NOVA LEITURA======================================")
            sleep(0.2)

        except Exception as e:
            # Se cair aqui, provavelmente o objeto 'elementos' perdeu a referência (app fechou)
            print(f"\n[ALERTA] Conexão perdida ou erro: {e}")
            print("Reiniciando processo de monitoramento...")
            sleep(2)
            # Tenta restabelecer tudo
            app_sysco, main_window = garantir_app_aberto(bot, app_path, "SycoDrive v1.9.7")
            elementos = mapear_elementos(bot, main_window)
    # Implement here your logic...
    #app_path = r"C:\Users\4211331\OneDrive - Jabil\Documents\SycoDrive\SycoDrive\SycoDrive.exe"

    #bot.execute(app_path)

    # Uncomment to mark this task as finished on BotMaestro
    # maestro.finish_task(
    #     task_id=execution.task_id,
    #     status=AutomationTaskFinishStatus.SUCCESS,
    #     message="Task Finished OK."
    # )


def not_found(label):
    print(f"Element not found: {label}")


if __name__ == '__main__':
    run_monitor(APP_PATH)