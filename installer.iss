; Inno Setup script. Run build.ps1, which compiles the game first.
#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

[Setup]
AppId={{B928132F-4CDE-43D9-918D-A153DA1CB404}
AppName=LED Baseball
AppVersion={#AppVersion}
AppVerName=LED Baseball {#AppVersion}
DefaultDirName={autopf}\LED Baseball
DefaultGroupName=LED Baseball
DisableProgramGroupPage=yes
; Installs for the current user, so no administrator password is needed.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=dist
OutputBaseFilename=LEDBaseballSetup-{#AppVersion}
UninstallDisplayIcon={app}\LEDBaseball.exe
SetupIconFile=assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Put a shortcut on the &desktop"

[InstallDelete]
; Clear the old version's libraries when upgrading.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\LEDBaseball\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\LED Baseball"; Filename: "{app}\LEDBaseball.exe"
Name: "{autodesktop}\LED Baseball"; Filename: "{app}\LEDBaseball.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\LEDBaseball.exe"; Description: "&Play LED Baseball now"; Flags: nowait postinstall skipifsilent
