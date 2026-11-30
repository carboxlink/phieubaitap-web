#define AppName "PhieuBaiTap"
#define AppVersion "1.1.0"

[Setup]
AppId={{A48B8660-AF89-4A69-A9DD-642CA84620F2}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={localappdata}\Programs\{#AppName}
DefaultGroupName={#AppName}
PrivilegesRequired=lowest
ArchitecturesInstallIn64BitMode=x64
OutputDir=..\dist\installer
OutputBaseFilename=PhieuBaiTap-Setup-{#AppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
Uninstallable=yes

[Tasks]
Name: "desktopicon"; Description: "Tạo lối tắt ngoài màn hình Desktop"; GroupDescription: "Lối tắt:"

[Files]
Source: "..\dist\PhieuBaiTap\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\PhieuBaiTap.exe"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\PhieuBaiTap.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\PhieuBaiTap.exe"; Description: "Mở {#AppName}"; Flags: nowait postinstall skipifsilent
