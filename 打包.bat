@echo off
chcp 65001 >nul
echo ========================================
echo          ICO转换工具 一键打包脚本
echo ========================================
echo.

set "SCRIPT_NAME=ICON转换工具.py"
set "EXE_NAME=ICONConversionTool"
set "ICON_PATH=misc/logo.ico"
set "DIST_DIR=release"



:: 1. 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python环境，请先安装Python并添加到系统环境变量！
    pause
    exit /b 1
)
echo [成功] 检测到Python环境

:: 2. 安装/升级所需依赖库
echo.
echo [开始] 安装/升级依赖库...
pip install --upgrade pip >nul
pip install --upgrade pillow pyinstaller >nul
if errorlevel 1 (
    echo [错误] 依赖库安装失败！
    pause
    exit /b 1
)
echo [成功] 依赖库安装完成

:: 3. 定义变量（可根据实际情况修改）


:: 4. 检查代码文件是否存在
if not exist "%SCRIPT_NAME%" (
    echo [错误] 未找到代码文件：%SCRIPT_NAME%
    pause
    exit /b 1
)

:: 5. 执行打包命令
echo.
echo [开始] 执行打包命令...
if exist "%ICON_PATH%" (
    :: 有图标文件的打包命令
    pyinstaller -F -w -i "%ICON_PATH%" ^
    --add-data "misc;misc" ^
    --hidden-import=PIL.ImageTk ^
    --name "%EXE_NAME%" ^
    "%SCRIPT_NAME%" ^
    --distpath "%DIST_DIR%"
) else (
    :: 无图标文件的打包命令（注释掉图标相关参数）
    pyinstaller -F -w ^
    --hidden-import=PIL.ImageTk ^
    --name "%EXE_NAME%" ^
    "%SCRIPT_NAME%" ^
    --distpath "%DIST_DIR%"
)

:: 6. 检查打包结果
if exist "%DIST_DIR%\%EXE_NAME%.exe" (
    echo.
    echo ========================================
    echo [成功] 打包完成！
    echo EXE文件路径：%cd%\%DIST_DIR%\%EXE_NAME%.exe
    echo ========================================
) else (
    echo.
    echo [错误] 打包失败！
    pause
    exit /b 1
)

:: 7. 清理临时文件（可选）
echo.
echo [可选] 是否清理打包临时文件？(Y/N)
set /p "CLEAR=请输入："
if /i "%CLEAR%"=="Y" (
    echo 正在清理...
    if exist "build" rmdir /s /q "build"
    if exist "%EXE_NAME%.spec" del /f /q "%EXE_NAME%.spec"
    echo 清理完成！
)

echo.
echo 按任意键退出...
pause >nul
exit /b 0