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


load_dotenv()

appPath = os.getenv("appPath")

def findElements(app_path):
    # Runner passes the server url, the id of the task being executed,
    # the access token and the parameters that this task receives (when applicable).
    maestro = BotMaestroSDK.from_sys_args()
    ## Fetch the BotExecution with details from the task, including parameters
    execution = maestro.get_execution()

    print(f"Task ID is: {execution.task_id}")
    print(f"Task Parameters are: {execution.parameters}")

    bot = DesktopBot()

    # Implement here your logic...
    #app_path = r"C:\Users\4211331\OneDrive - Jabil\Documents\SycoDrive\SycoDrive\SycoDrive.exe"

    #bot.execute(app_path)

    
    print("Verificando se o programa SycoDrive está aberto...")

    try:

        appSysco = bot.connect_to_app(
                    backend = Backend.UIA,
                    path = app_path,
                    timeout=6000,
                    title = "SycoDrive v1.9.7")
        
        #print(appSysco.top_window().window_text())

    except pywinauto.application.ProcessNotFoundError:
        print("O programa SycoDrive está fechado. Executando programa...")
        print('SycoDrive está fechado. Executando-o agora mesmo.')
        bot.execute(
                    file_path = app_path
        )

        appSysco = bot.connect_to_app(
        backend = Backend.UIA,
        path = app_path,
        timeout=6000,
        title = "SycoDrive v1.9.7")


    except RuntimeError:
        programFound = False
        print("Verificando se o SycoDrive está em execução...")
        for proc in psutil.process_iter(['name']):
            if proc.info['name'].lower() == 'sycodrive.exe':
                programFound = True
                print(proc.info['name'].lower(), 'encontrado!')
                break

        if not programFound:

            print('SycoDrive está fechado. Executando-o agora mesmo.')
            bot.execute(
                        file_path = app_path
            )
            appSysco = bot.connect_to_app(
            backend = Backend.UIA,
            path = app_path,
            timeout=6000,
            title = "SycoDrive v1.9.7")

         
        
        else:
            print("Executando barra de tarefas")
            appTaskBar = bot.connect_to_app(
            backend = Backend.UIA,
            timeout=6000,
            title = "Taskbar")
            


            print(appTaskBar.window())
            print(appTaskBar.top_window().window_text())
            print(f'Appid: {app_path}')
            syscoDriveTaskBar = bot.find_app_element(
                                    from_parent_window=appTaskBar.top_window(),
                                    #title = 'SycoDrive.exe - Shortcut - 1 running window', 
                                    #control_type = 'Button',
                                    auto_id = f'Appid: {app_path}')
            

            if syscoDriveTaskBar:
                print("Butao ok")
                syscoDriveTaskBar.click_input()
            else:
                raise Exception("Falha ao conectar-se na barra de tarefas.")

            
        print(appSysco.top_window().window_text())


    mainWindow = appSysco.top_window()
    mainWindow.set_focus()
    #    print(app)
    

    #first_field = bot.find_app_element(from_parent_window = app.top_window(), auto_id = "textBoxPeopleFirstName")
    

    peakCurrent = bot.find_app_element(from_parent_window=appSysco.top_window(),
                                      title="PeakCurrent", 
                                      control_type="Spinner")
    
    if peakCurrent:
        print("Primeiro elemento encontrado...")
    else:
        print("Primeiro elemento não encontrado. Clicando em diagnóstico!")
        diagnosisButton = bot.find_app_element(
                                    from_parent_window=appSysco.top_window(),
                                    title="DIAGNOSIS", 
                                    control_type="CheckBox")
        
        diagnosisButton.click_input()

        peakCurrent = bot.find_app_element(from_parent_window=appSysco.top_window(),
                                    title="PeakCurrent", 
                                    control_type="Spinner")




    motorCurrent = mainWindow.child_window(#from_parent_window=app.top_window(),
                                      title="MotorCurrent", 
                                      control_type="Spinner")
    
    ratedFrequency = mainWindow.child_window(#from_parent_window=app.top_window(),
                                      title="RatedFrequency", 
                                      control_type="Spinner")
    
    motorVoltage = mainWindow.child_window(#from_parent_window=app.top_window(),
                                      title="MotorVoltage", 
                                      control_type="Spinner")

    
    dcLinkVoltage = mainWindow.child_window(#from_parent_window=app.top_window(),
                                    title="DCLinkVoltage", 
                                    control_type="Spinner")
    
    activePower = mainWindow.child_window(#from_parent_window=app.top_window(),
                                    title="ActivePower", 
                                    control_type="Spinner")
    
    actualFrequency = mainWindow.child_window(#from_parent_window=app.top_window(),
                                    title="ActualFrequency", 
                                    control_type="Spinner")


    


    while True:
    
        peakCurrentValue = peakCurrent.iface_value.CurrentValue
        print(f'Corrente de pico: {peakCurrentValue}')
    

        motorCurrentValue = motorCurrent.iface_value.CurrentValue
        print(f'Corrente do motor: {motorCurrentValue}')
        

        ratedFrequencyValue = ratedFrequency.iface_value.CurrentValue
        print(f'Frequência: {ratedFrequencyValue}')
        

        motorVoltageValue = motorVoltage.iface_value.CurrentValue
        print(f'Tensão do motor: {motorVoltageValue}')
        

        dcLinkVoltageValue = dcLinkVoltage.iface_value.CurrentValue
        print(f'Tensão DC: {dcLinkVoltageValue}')
        

        activePowerValue = activePower.iface_value.CurrentValue
        print(f'Potência ativa: {activePowerValue}')
        

        actualFrequencyValue = actualFrequency.iface_value.CurrentValue
        print(f'Frequência atual: {actualFrequencyValue}')

        sleep(1)
        print("==============================NOVO LOOP=========================")
    
        









    # Uncomment to mark this task as finished on BotMaestro
    # maestro.finish_task(
    #     task_id=execution.task_id,
    #     status=AutomationTaskFinishStatus.SUCCESS,
    #     message="Task Finished OK."
    # )

def not_found(label):
    print(f"Element not found: {label}")


if __name__ == '__main__':
    findElements(appPath)