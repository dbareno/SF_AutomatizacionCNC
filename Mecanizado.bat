@echo off
CALL C:\Users\dibareno\AppData\Local\anaconda3\Scripts\activate.bat CNC

for /L %%i in (1,1,3) do (
    python main.py ConsultaMecanizados
    echo ejecucion numero %%i
    if %%i lss 3 (
        timeout /t 420 /nobreak >nul
    )
)
