[Setup]
AppId={{7A9B4B84-2B5B-4C41-97E4-6D1DFEF9C33B}
AppName=PDF Cleaner Pro
AppVersion=1.0.0
AppPublisher=PDF Cleaner Pro
DefaultDirName={autopf}\PDF Cleaner Pro
DefaultGroupName=PDF Cleaner Pro
DisableProgramGroupPage=yes
OutputDir=installer_output
OutputBaseFilename=PDFCleanerProSetup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\PDFCleanerPro.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\PDF Cleaner Pro"; Filename: "{app}\PDFCleanerPro.exe"
Name: "{autodesktop}\PDF Cleaner Pro"; Filename: "{app}\PDFCleanerPro.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\PDFCleanerPro.exe"; Description: "{cm:LaunchProgram,PDF Cleaner Pro}"; Flags: nowait postinstall skipifsilent

