#define MyAppName "bankDEV"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Rada"
#define MyAppExeName "bankDEV.exe"

[Setup]
AppId={{A0D9B37D-8D1C-4D44-9A74-BA4E1C4BDEV1}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\bankDEV
DefaultGroupName=bankDEV
DisableProgramGroupPage=yes
OutputDir=..\build\installer
OutputBaseFilename=bankDEV-Setup
SetupIconFile=bankDEV.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
ArchitecturesInstallIn64BitMode=x64
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Files]
Source: "..\build\app-image\bankDEV\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; GroupDescription: "Atalhos:"

[Icons]
Name: "{autoprograms}\bankDEV"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\bankDEV"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Abrir bankDEV"; Flags: nowait postinstall skipifsilent
