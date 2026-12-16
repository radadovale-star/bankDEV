#define MyAppName "bankDEV"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Rada"
#define MyAppExeName "bankDEV.exe"

[Setup]
AppId={{A0D9B37D-8D1C-4D44-9A74-BA4E1C4BDE01}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
; Instala somente para a conta atual, sem exigir administrador.
PrivilegesRequired=lowest
DefaultDirName={localappdata}\Programs\bankDEV
DefaultGroupName=bankDEV
DisableProgramGroupPage=yes
OutputDir=..\build\installer
OutputBaseFilename=bankDEV-Setup-Usuario
SetupIconFile=bankDEV.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
ArchitecturesInstallIn64BitMode=x64
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Files]
Source: "..\build\app-image\bankDEV\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Tasks]
Name: "desktopicon"; Description: "Criar atalho do bankDEV na área de trabalho"; GroupDescription: "Atalhos:"
Name: "senhagitdesktop"; Description: "Criar atalho da SenhaGIT na área de trabalho"; GroupDescription: "Atalhos:"

[Icons]
Name: "{autoprograms}\bankDEV"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\bankDEV"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
Name: "{autoprograms}\SenhaGIT - bankDEV"; Filename: "{app}\SenhaGIT.exe"
Name: "{autodesktop}\SenhaGIT - bankDEV"; Filename: "{app}\SenhaGIT.exe"; Tasks: senhagitdesktop

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Abrir bankDEV"; Flags: nowait postinstall skipifsilent
