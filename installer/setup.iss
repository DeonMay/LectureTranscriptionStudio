#define MyAppName "Lecture Transcription Studio"
#define MyAppVersion "1.1.0"
#define MyAppExeName "LectureTranscriptionStudio.exe"
[Setup]
AppId={{D6B30A2C-8E9D-4F44-A2C1-7D10C8F9A321}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\Lecture Transcription Studio
DefaultGroupName={#MyAppName}
OutputDir=Output
OutputBaseFilename=LectureTranscriptionStudio-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
[Files]
Source: "..\dist\LectureTranscriptionStudio\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"
[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Launch {#MyAppName}"; Flags: postinstall nowait skipifsilent
