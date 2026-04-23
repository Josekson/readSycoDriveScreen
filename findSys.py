import psutil

print(psutil.process_iter(['name']).__dir__)
for proc in psutil.process_iter(['name']):
    if 'sy' in proc.info['name'].lower() == 'sycodrive.exe':
        print(proc.info['name'].lower())

