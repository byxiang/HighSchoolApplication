@echo off
chcp 65001 >nul
echo ============================================
echo   微信开发者工具（绕过系统代理启动）
echo ============================================
echo.
echo 说明：本机 PAC 配置指向 127.0.0.1:1080 但该端口无服务，
echo       导致开发者工具加载不到内部运行时文件。
echo       此脚本让开发者工具忽略代理直连启动。
echo.

set "DT=C:\Program Files (x86)\Tencent\微信web开发者工具\wechatdevtools.exe"
if not exist "%DT%" (
  echo [错误] 没找到开发者工具：%DT%
  echo 请把脚本里的 DT 路径改成你的安装路径。
  pause
  exit /b 1
)

echo 正在启动...
start "" "%DT%" --no-proxy-server --ignore-certificate-errors

echo.
echo 已启动。等界面出来后：
echo   1) 导入项目，目录选 C:\Cassie\HighSchoolExam
echo   2) AppID 选“测试号”
echo   3) 点编译
echo.
echo 如果仍然白屏，说明需要清掉失效的 PAC 配置，见 README。
timeout /t 6 >nul
