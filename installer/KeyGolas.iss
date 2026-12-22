[Setup]
AppId=KeyGolas.JossMair
AppName=KeyGolas
AppVersion=1.3.12
DefaultDirName={localappdata}\Programs\KeyGolas
DefaultGroupName=KeyGolas
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
OutputBaseFilename=KeyGolas-1.3.12-Setup
SetupIconFile=KeyGolas.ico
UninstallDisplayIcon={app}\KeyGolas.exe
Compression=lzma2
SolidCompression=yes
CloseApplications=yes
[Languages]
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
[Files]
Source: "..\dist\KeyGolas-1.3.12\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{autoprograms}\KeyGolas"; Filename: "{app}\KeyGolas.exe"
