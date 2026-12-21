[Setup]
AppName=Ultron
AppVersion=1.0.0
DefaultDirName={localappdata}\Programs\Ultron
PrivilegesRequired=lowest
OutputDir=..\..\dist
OutputBaseFilename=UltronSetup
ArchitecturesAllowed=x64compatible
[Files]
Source: "..\..\dist\Ultron\*"; DestDir: "{app}"; Flags: recursesubdirs
[Icons]
Name: "{userprograms}\Ultron"; Filename: "{app}\Ultron.exe"
Name: "{userprograms}\Ultron Voice Settings"; Filename: "{app}\Ultron.exe"; Parameters: "--settings"
