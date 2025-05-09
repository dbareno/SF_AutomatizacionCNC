@echo off
CALL C:\Users\dibareno\AppData\Local\anaconda3\Scripts\activate.bat CNC

for /L %%i in (1,1,3) do (
    python main.py ConsultaMecanizados
    python main.py Topes23
    echo ejecucion numero %%i
    if %%i lss 2 (
        timeout /t 420 /nobreak >nul
    )
)
