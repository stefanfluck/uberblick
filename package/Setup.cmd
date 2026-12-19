@echo off
rem Uberblick setup: creates a shortcut on the desktop and one in the Start menu,
rem then opens the app. It installs nothing and changes nothing else.
rem For tests: "Setup.cmd <folder>" creates the shortcuts in that folder and opens nothing.
setlocal DisableDelayedExpansion
title Uberblick setup
set "APPDIR=%~dp0"
set "TESTDIR=%~1"
if not exist "%~dp0uberblick.html" goto missing

"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoProfile -Command ^
 "$ErrorActionPreference = 'Stop';" ^
 "$browser = @(${env:ProgramFiles(x86)}, $env:ProgramFiles, $env:LOCALAPPDATA) | Where-Object { $_ } | ForEach-Object { $_ + '\Microsoft\Edge\Application\msedge.exe'; $_ + '\Google\Chrome\Application\chrome.exe' } | Sort-Object { $_ -like '*chrome.exe' } | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1;" ^
 "if (-not $browser) { throw 'Microsoft Edge or Google Chrome was not found.' }" ^
 "$shell = New-Object -ComObject WScript.Shell;" ^
 "$folders = if ($env:TESTDIR) { ($env:TESTDIR + '\Desktop'), ($env:TESTDIR + '\Start') } else { $shell.SpecialFolders.Item('Desktop'), $shell.SpecialFolders.Item('Programs') };" ^
 "foreach ($folder in $folders) {" ^
 "  $link = $shell.CreateShortcut($folder + '\Uberblick.lnk');" ^
 "  $link.TargetPath = $browser;" ^
 "  $link.Arguments = '--app=' + ([Uri]($env:APPDIR + 'uberblick.html')).AbsoluteUri;" ^
 "  $link.IconLocation = $env:APPDIR + 'uberblick.ico,0';" ^
 "  $link.Description = 'Uberblick';" ^
 "  $link.Save()" ^
 "}" ^
 "if (-not $env:TESTDIR) { Invoke-Item -LiteralPath ($folders[0] + '\Uberblick.lnk') }"
if errorlevel 1 goto failed

echo.
echo  Done. Uberblick is now on your desktop and in the Start menu.
echo.
if not defined TESTDIR timeout /t 6 >nul
exit /b 0

:missing
echo.
echo  uberblick.html was not found next to this file.
echo  Unzip the whole zip file first: right-click it and choose "Extract All...".
echo  Then start Setup.cmd in the unzipped folder.
echo.
if not defined TESTDIR pause
exit /b 1

:failed
echo.
echo  The shortcuts could not be created.
echo  You can still use Uberblick: double-click uberblick.html.
echo.
if not defined TESTDIR pause
exit /b 1
