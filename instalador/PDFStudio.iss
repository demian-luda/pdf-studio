; Instalador de un solo archivo de PDF Studio (Inno Setup 6). Lo arma GitHub Actions
; (.github/workflows/release.yml) con herramientas/empaquetar.py --setup-desde CARPETA:
;   ISCC.exe /DVersion=0.5.0 /DOrigen="dist\PDF Studio" /DSalida=dist instalador\PDFStudio.iss
;
; Instala para el usuario actual, sin pedir administrador, en la MISMA carpeta y con las mismas
; claves del registro que instalar.ps1 (el instalador del ZIP): instalar una versión nueva encima
; actualiza sin tocar %APPDATA%\PDFStudio (firmas, posiciones, registros) ni las preferencias
; (HKCU\Software\PDFStudio). Si antes se instaló con el ZIP, se reemplaza esa instalación y su
; entrada de «Aplicaciones instaladas», para que no queden dos.
; Al desinstalar se borran la carpeta de la app, los accesos directos, las claves del registro y
; %LOCALAPPDATA%\PDFStudio (cachés y programas que se pueden volver a bajar); los datos del usuario
; quedan.

#ifndef Version
  #define Version "0.0.0"
#endif
#ifndef Origen
  #define Origen "..\dist\PDF Studio"
#endif
#ifndef Salida
  #define Salida "..\dist"
#endif
#ifndef NombreSalida
  #define NombreSalida "PDFStudio-" + Version + "-Setup"
#endif

; Mismo nombre que crea la app al abrirse (pdf_studio/instancia.py, MUTEX_APP_ABIERTA)
#define MutexApp "PDFStudioAbierto"

[Setup]
; El AppId no cambia nunca: así Windows reconoce cada versión nueva como una actualización
AppId={{87131D3D-77BA-4A70-9E06-256BC9AB0EE5}
AppName=PDF Studio
AppVersion={#Version}
AppVerName=PDF Studio {#Version} (beta)
AppPublisher=PDF Studio (software libre, AGPL-3.0)
AppPublisherURL=https://github.com/demian-luda/pdf-studio
AppSupportURL=https://github.com/demian-luda/pdf-studio/issues
AppUpdatesURL=https://github.com/demian-luda/pdf-studio/releases/latest
AppCopyright=Software libre bajo la licencia GNU AGPL-3.0
VersionInfoVersion={#Version}
VersionInfoDescription=Instalador de PDF Studio
VersionInfoProductName=PDF Studio
; Por usuario y sin administrador (nunca muestra el cartel de UAC)
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=
DefaultDirName={localappdata}\Programs\PDF Studio
DisableDirPage=yes
DisableProgramGroupPage=yes
DisableWelcomePage=no
DisableReadyPage=no
UsePreviousAppDir=no
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
WizardStyle=modern
SetupIconFile=..\pdf_studio\recursos\logo.ico
#ifdef ImagenGrande
WizardImageFile={#ImagenGrande}
#endif
#ifdef ImagenChica
WizardSmallImageFile={#ImagenChica}
#endif
UninstallDisplayName=PDF Studio
UninstallDisplayIcon={app}\PDFStudio.exe
OutputDir={#Salida}
OutputBaseFilename={#NombreSalida}
Compression=lzma2/max
SolidCompression=yes
TimeStampsInUTC=yes
; Si PDF Studio está abierto, se pide cerrarlo (instalar y desinstalar)
AppMutex={#MutexApp}
CloseApplications=yes
RestartApplications=no
SetupMutex=PDFStudioInstalador
ChangesAssociations=yes
SetupLogging=yes

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[Messages]
; En español rioplatense (los demás textos salen de Spanish.isl)
SetupAppTitle=Instalar PDF Studio
SetupWindowTitle=Instalar %1
WelcomeLabel1=Te damos la bienvenida a PDF Studio
WelcomeLabel2=Se va a instalar [name/ver] en tu computadora.%n%nNo hace falta ser administrador ni instalar nada más: el reconocimiento de texto (OCR) y la compresión ya vienen incluidos.%n%nSi tenés PDF Studio abierto, cerralo antes de seguir.
ReadyLabel1=Todo listo para instalar PDF Studio.
ReadyLabel2a=Hacé clic en «Instalar» para empezar.
ReadyLabel2b=Hacé clic en «Instalar» para empezar.
FinishedHeadingLabel=Listo: PDF Studio quedó instalado
FinishedLabelNoIcons=PDF Studio quedó instalado en tu computadora.
FinishedLabel=PDF Studio quedó instalado en tu computadora. Lo encontrás en el escritorio y en el menú Inicio.
ClickFinish=Hacé clic en «Finalizar» para cerrar el instalador.
ExitSetupMessage=La instalación no terminó: si salís ahora, PDF Studio no queda instalado.%n%nPodés volver a abrir el instalador cuando quieras.%n%n¿Salir de la instalación?
SetupAppRunningError=PDF Studio está abierto.%n%nCerralo y hacé clic en «Aceptar» para seguir, o en «Cancelar» para salir.
UninstallAppRunningError=PDF Studio está abierto.%n%nCerralo y hacé clic en «Aceptar» para seguir, o en «Cancelar» para salir.
ConfirmUninstall=¿Querés desinstalar %1?%n%nTus firmas guardadas y tu configuración se conservan.
UninstalledAll=%1 se desinstaló. Tus firmas guardadas y tu configuración se conservan, por si lo volvés a instalar.
WizardPreparing=Preparando la instalación

[InstallDelete]
; Una versión nueva reemplaza la anterior completa (como instalar.ps1): no quedan archivos viejos
Type: filesandordirs; Name: "{app}\_internal"
Type: filesandordirs; Name: "{app}\tesseract"
Type: filesandordirs; Name: "{app}\ghostscript"
; Restos de una instalación hecha con el ZIP (instalar.ps1)
Type: files; Name: "{app}\desinstalar.ps1"

[Files]
Source: "{#Origen}\PDFStudio\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#Origen}\LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Origen}\LICENCIAS-TERCEROS.txt"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Origen}\LEEME.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "{#Origen}\VERSION.txt"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
; Los mismos accesos directos que crea instalar.ps1 (mismo nombre: se reemplazan)
Name: "{userprograms}\PDF Studio"; Filename: "{app}\PDFStudio.exe"; WorkingDir: "{app}"; Comment: "PDF Studio: editor de PDF libre y gratuito"
Name: "{userdesktop}\PDF Studio"; Filename: "{app}\PDFStudio.exe"; WorkingDir: "{app}"; Comment: "PDF Studio: editor de PDF libre y gratuito"

[Registry]
; La entrada de «Aplicaciones instaladas» del instalador del ZIP: la reemplaza la de este instalador
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Uninstall\PDFStudio"; Flags: deletekey dontcreatekey
; «Abrir con» para los PDF (no cambia el programa predeterminado), igual que instalar.ps1
Root: HKCU; Subkey: "Software\Classes\Applications\PDFStudio.exe"; ValueType: string; ValueName: "FriendlyAppName"; ValueData: "PDF Studio"; Flags: uninsdeletekey
Root: HKCU; Subkey: "Software\Classes\Applications\PDFStudio.exe\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\PDFStudio.exe"" ""%1"""
Root: HKCU; Subkey: "Software\Classes\Applications\PDFStudio.exe\SupportedTypes"; ValueType: string; ValueName: ".pdf"; ValueData: ""
Root: HKCU; Subkey: "Software\Classes\.pdf\OpenWithList\PDFStudio.exe"; Flags: uninsdeletekey

[Run]
Filename: "{app}\PDFStudio.exe"; Description: "Abrir PDF Studio"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Lo que la app genera y se puede volver a armar. Los datos del usuario (%APPDATA%\PDFStudio)
; y las preferencias (HKCU\Software\PDFStudio) quedan.
Type: filesandordirs; Name: "{app}"
Type: filesandordirs; Name: "{localappdata}\PDFStudio"
