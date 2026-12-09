; *** Textos del instalador y del desinstalador de PDF Studio en español rioplatense (con «vos») ***
;
; Basado en Spanish.isl de Inno Setup 6.7.4 (mantenido por Jorge Andres Brugger,
; https://github.com/jrsoftware/issrc/blob/is-6_7_4/Files/Languages/Spanish.isl), con todos los
; textos pasados a «vos», como el resto de PDF Studio. Tiene las mismas claves que Default.isl
; de esa versión (tests/test_setup.py lo verifica). Al actualizar Inno Setup, comparar las claves
; con el Default.isl nuevo y traducir las que falten.
;
; Va en UTF-8 con BOM.

[LangOptions]
LanguageName=Español (Argentina)
LanguageID=$2c0a
LanguageCodePage=1252

[Messages]

; *** Títulos
SetupAppTitle=Instalar PDF Studio
SetupWindowTitle=Instalar %1
UninstallAppTitle=Desinstalar
UninstallAppFullTitle=Desinstalar %1

; *** Comunes
InformationTitle=Información
ConfirmTitle=Confirmar
ErrorTitle=Error

; *** Mensajes del cargador del instalador
SetupLdrStartupMessage=Se va a instalar %1. ¿Querés seguir?
LdrCannotCreateTemp=No se pudo crear un archivo temporal. La instalación se canceló.
LdrCannotExecTemp=No se pudo abrir un archivo de la carpeta temporal. La instalación se canceló.
HelpTextNote=

; *** Errores al arrancar
LastErrorMessage=%1.%n%nError %2: %3
SetupFileMissing=Falta el archivo %1 en la carpeta del instalador. Volvé a bajar el instalador.
SetupFileCorrupt=Los archivos del instalador están dañados. Volvé a bajar el instalador.
SetupFileCorruptOrWrongVer=Los archivos del instalador están dañados o no corresponden a esta versión. Volvé a bajar el instalador.
InvalidParameter=Se pasó un parámetro que no es válido en la línea de comandos:%n%n%1
SetupAlreadyRunning=El instalador ya está abierto.
WindowsVersionNotSupported=Este programa no funciona con la versión de Windows de tu computadora.
WindowsServicePackRequired=Este programa necesita %1 Service Pack %2 o posterior.
NotOnThisPlatform=Este programa no funciona en %1.
OnlyOnThisPlatform=Este programa solo funciona en %1.
OnlyOnTheseArchitectures=Este programa solo se puede instalar en versiones de Windows para estos procesadores:%n%n%1
WinVersionTooLowError=Este programa necesita %1 versión %2 o posterior.
WinVersionTooHighError=Este programa no se puede instalar en %1 versión %2 o posterior.
AdminPrivilegesRequired=Para instalar este programa tenés que entrar con una cuenta de administrador.
PowerUserPrivilegesRequired=Para instalar este programa tenés que entrar con una cuenta de administrador o de usuario avanzado.
SetupAppRunningError=PDF Studio está abierto.%n%nCerralo y hacé clic en «Aceptar» para seguir, o en «Cancelar» para salir.
UninstallAppRunningError=PDF Studio está abierto.%n%nCerralo y hacé clic en «Aceptar» para seguir, o en «Cancelar» para salir.

; *** Preguntas al arrancar
PrivilegesRequiredOverrideTitle=Elegí cómo instalar
PrivilegesRequiredOverrideInstruction=Elegí para quién instalar
PrivilegesRequiredOverrideText1=%1 se puede instalar para todos los usuarios (hace falta ser administrador) o solo para vos.
PrivilegesRequiredOverrideText2=%1 se puede instalar solo para vos o para todos los usuarios (hace falta ser administrador).
PrivilegesRequiredOverrideAllUsers=Instalar para &todos los usuarios
PrivilegesRequiredOverrideAllUsersRecommended=Instalar para &todos los usuarios (recomendado)
PrivilegesRequiredOverrideCurrentUser=Instalar solo para &mí
PrivilegesRequiredOverrideCurrentUserRecommended=Instalar solo para &mí (recomendado)

; *** Otros errores
ErrorCreatingDir=El instalador no pudo crear la carpeta «%1»
ErrorTooManyFilesInDir=No se pudo crear un archivo en la carpeta «%1» porque tiene demasiados archivos

; *** Comunes del instalador
ExitSetupTitle=Salir de la instalación
ExitSetupMessage=La instalación no terminó: si salís ahora, PDF Studio no queda instalado.%n%nPodés volver a abrir el instalador cuando quieras.%n%n¿Salir de la instalación?
AboutSetupMenuItem=&Acerca del instalador...
AboutSetupTitle=Acerca del instalador
AboutSetupMessage=%1 versión %2%n%3%n%nSitio web de %1:%n%4
AboutSetupNote=
TranslatorNote=Traducción al español rioplatense basada en la de Jorge Andres Brugger

; *** Botones
ButtonBack=< &Atrás
ButtonNext=&Siguiente >
ButtonInstall=&Instalar
ButtonOK=Aceptar
ButtonCancel=Cancelar
ButtonYes=&Sí
ButtonYesToAll=Sí a &todo
ButtonNo=&No
ButtonNoToAll=N&o a todo
ButtonFinish=&Finalizar
ButtonBrowse=&Buscar...
ButtonWizardBrowse=&Buscar...
ButtonNewFolder=&Crear carpeta nueva

; *** Elegir el idioma
SelectLanguageTitle=Elegí el idioma de la instalación
SelectLanguageLabel=Elegí el idioma que querés usar durante la instalación.

; *** Textos comunes del asistente
ClickNext=Hacé clic en «Siguiente» para seguir, o en «Cancelar» para salir del instalador.
BeveledLabel=
BrowseDialogTitle=Buscar carpeta
BrowseDialogLabel=Elegí una carpeta y hacé clic en «Aceptar».
NewFolderName=Carpeta nueva

; *** Bienvenida
WelcomeLabel1=Te damos la bienvenida a PDF Studio
WelcomeLabel2=Se va a instalar [name/ver] en tu computadora.%n%nNo hace falta ser administrador ni instalar nada más: el reconocimiento de texto (OCR) y la compresión ya vienen incluidos.%n%nSi tenés PDF Studio abierto, cerralo antes de seguir.

; *** Contraseña
WizardPassword=Contraseña
PasswordLabel1=Esta instalación está protegida con contraseña.
PasswordLabel3=Escribí la contraseña y hacé clic en «Siguiente» para seguir. Se distinguen mayúsculas y minúsculas.
PasswordEditLabel=&Contraseña:
IncorrectPassword=La contraseña no es correcta. Probá de nuevo.

; *** Licencia
WizardLicense=Licencia
LicenseLabel=Leé esta información antes de seguir.
LicenseLabel3=Leé la licencia. Para seguir con la instalación tenés que aceptarla.
LicenseAccepted=A&cepto la licencia
LicenseNotAccepted=&No acepto la licencia

; *** Información
WizardInfoBefore=Información
InfoBeforeLabel=Leé esta información antes de seguir.
InfoBeforeClickLabel=Cuando quieras seguir con la instalación, hacé clic en «Siguiente».
WizardInfoAfter=Información
InfoAfterLabel=Leé esta información antes de seguir.
InfoAfterClickLabel=Cuando quieras seguir, hacé clic en «Siguiente».

; *** Datos del usuario
WizardUserInfo=Tus datos
UserInfoDesc=Escribí tus datos.
UserInfoName=&Nombre:
UserInfoOrg=&Organización:
UserInfoSerial=Número de &serie:
UserInfoNameRequired=Tenés que escribir un nombre.

; *** Carpeta de destino
WizardSelectDir=Elegí la carpeta de destino
SelectDirDesc=¿Dónde querés instalar [name]?
SelectDirLabel3=[name] se va a instalar en esta carpeta.
SelectDirBrowseLabel=Para seguir, hacé clic en «Siguiente». Si querés elegir otra carpeta, hacé clic en «Buscar».
DiskSpaceGBLabel=Hacen falta al menos [gb] GB libres en el disco.
DiskSpaceMBLabel=Hacen falta al menos [mb] MB libres en el disco.
CannotInstallToNetworkDrive=No se puede instalar en una unidad de red.
CannotInstallToUNCPath=No se puede instalar en una ruta UNC.
InvalidPath=Tenés que escribir una ruta completa con la letra de la unidad, por ejemplo:%n%nC:\APP%n%no una ruta UNC de esta forma:%n%n\\servidor\compartido
InvalidDrive=La unidad o la ruta UNC que elegiste no existe o no se puede usar. Elegí otra.
DiskSpaceWarningTitle=No hay espacio suficiente
DiskSpaceWarning=La instalación necesita al menos %1 KB libres, pero en la unidad elegida hay solo %2 KB.%n%n¿Querés seguir igual?
DirNameTooLong=El nombre de la carpeta o la ruta es demasiado largo.
InvalidDirName=El nombre de la carpeta no es válido.
BadDirName32=El nombre de una carpeta no puede tener estos caracteres:%n%n%1
DirExistsTitle=La carpeta ya existe
DirExists=La carpeta:%n%n%1%n%nya existe. ¿Querés instalar ahí igual?
DirDoesntExistTitle=La carpeta no existe
DirDoesntExist=La carpeta:%n%n%1%n%nno existe. ¿Querés crearla?

; *** Componentes
WizardSelectComponents=Elegí los componentes
SelectComponentsDesc=¿Qué componentes querés instalar?
SelectComponentsLabel2=Marcá los componentes que querés instalar y desmarcá los que no. Cuando estés listo, hacé clic en «Siguiente».
FullInstallation=Instalación completa
; if possible don't translate 'Compact' as 'Minimal' (I mean 'Minimal' in your language)
CompactInstallation=Instalación compacta
CustomInstallation=Instalación personalizada
NoUninstallWarningTitle=Hay componentes instalados
NoUninstallWarning=Estos componentes ya están instalados en tu computadora:%n%n%1%n%nDesmarcarlos no los desinstala.%n%n¿Querés seguir igual?
ComponentSize1=%1 KB
ComponentSize2=%1 MB
ComponentsDiskSpaceGBLabel=Lo que elegiste necesita al menos [gb] GB libres en el disco.
ComponentsDiskSpaceMBLabel=Lo que elegiste necesita al menos [mb] MB libres en el disco.

; *** Tareas adicionales
WizardSelectTasks=Elegí las tareas adicionales
SelectTasksDesc=¿Qué más querés que haga el instalador?
SelectTasksLabel2=Elegí lo que querés que se haga al instalar [name] y hacé clic en «Siguiente».

; *** Carpeta del menú Inicio
WizardSelectProgramGroup=Elegí la carpeta del menú Inicio
SelectStartMenuFolderDesc=¿Dónde querés los accesos directos del programa?
SelectStartMenuFolderLabel3=Los accesos directos se van a crear en esta carpeta del menú Inicio.
SelectStartMenuFolderBrowseLabel=Para seguir, hacé clic en «Siguiente». Si querés elegir otra carpeta, hacé clic en «Buscar».
MustEnterGroupName=Tenés que escribir el nombre de una carpeta.
GroupNameTooLong=El nombre de la carpeta o la ruta es demasiado largo.
InvalidGroupName=El nombre de la carpeta no es válido.
BadGroupName=El nombre de la carpeta no puede tener estos caracteres:%n%n%1
NoProgramGroupCheck2=&No crear una carpeta en el menú Inicio

; *** Listo para instalar
WizardReady=Listo para instalar
ReadyLabel1=Todo listo para instalar PDF Studio.
ReadyLabel2a=Hacé clic en «Instalar» para empezar.
ReadyLabel2b=Hacé clic en «Instalar» para empezar.
ReadyMemoUserInfo=Tus datos:
ReadyMemoDir=Carpeta de destino:
ReadyMemoType=Tipo de instalación:
ReadyMemoComponents=Componentes elegidos:
ReadyMemoGroup=Carpeta del menú Inicio:
ReadyMemoTasks=Tareas adicionales:

; *** Descargas (TDownloadWizardPage y DownloadTemporaryFile)
DownloadingLabel2=Bajando archivos...
ButtonStopDownload=&Detener la descarga
StopDownload=¿Seguro que querés detener la descarga?
ErrorDownloadAborted=Se canceló la descarga
ErrorDownloadFailed=Falló la descarga: %1 %2
ErrorDownloadSizeFailed=No se pudo saber el tamaño: %1 %2
ErrorProgress=Progreso no válido: %1 de %2
ErrorFileSize=El tamaño del archivo no es el esperado: se esperaba %1 y es %2

; *** Extracción (TExtractionWizardPage y ExtractArchive)
ExtractingLabel=Extrayendo archivos...
ButtonStopExtraction=&Detener la extracción
StopExtraction=¿Seguro que querés detener la extracción?
ErrorExtractionAborted=Se canceló la extracción
ErrorExtractionFailed=Falló la extracción: %1

; *** Detalles de errores de extracción
ArchiveIncorrectPassword=La contraseña no es correcta
ArchiveIsCorrupted=El archivo comprimido está dañado
ArchiveUnsupportedFormat=El formato del archivo comprimido no es compatible

; *** Preparando la instalación
WizardPreparing=Preparando la instalación
PreparingDesc=El instalador se está preparando para instalar [name] en tu computadora.
PreviousInstallNotCompleted=No terminó una instalación o desinstalación anterior. Tenés que reiniciar la computadora para que termine.%n%nDespués de reiniciar, volvé a abrir el instalador para instalar [name].
CannotContinue=El instalador no puede seguir. Hacé clic en «Cancelar» para salir.
ApplicationsFound=Estos programas están usando archivos que el instalador tiene que actualizar. Te recomendamos dejar que el instalador los cierre.
ApplicationsFound2=Estos programas están usando archivos que el instalador tiene que actualizar. Te recomendamos dejar que el instalador los cierre. Cuando termine la instalación, va a intentar volver a abrirlos.
CloseApplications=&Cerrar los programas automáticamente
DontCloseApplications=&No cerrar los programas
ErrorCloseApplications=El instalador no pudo cerrar todos los programas. Antes de seguir, cerrá los programas que usen archivos que el instalador tiene que actualizar.
PrepareToInstallNeedsRestart=El instalador necesita reiniciar la computadora. Después de reiniciar, volvé a abrir el instalador para terminar de instalar [name].%n%n¿Querés reiniciar ahora?

; *** Instalando
WizardInstalling=Instalando
InstallingLabel=Esperá mientras se instala [name] en tu computadora.

; *** Instalación terminada
FinishedHeadingLabel=Listo: PDF Studio quedó instalado
FinishedLabelNoIcons=PDF Studio quedó instalado en tu computadora.
FinishedLabel=PDF Studio quedó instalado en tu computadora. Lo encontrás en el escritorio y en el menú Inicio.
ClickFinish=Hacé clic en «Finalizar» para cerrar el instalador.
FinishedRestartLabel=Para terminar de instalar [name] hay que reiniciar la computadora. ¿Querés reiniciarla ahora?
FinishedRestartMessage=Para terminar de instalar [name] hay que reiniciar la computadora.%n%n¿Querés reiniciarla ahora?
ShowReadmeCheck=Sí, quiero ver el archivo LÉAME
YesRadio=&Sí, reiniciar la computadora ahora
NoRadio=&No, la reinicio más tarde
; used for example as 'Run MyProg.exe'
RunEntryExec=Abrir %1
; used for example as 'View Readme.txt'
RunEntryShellExec=Ver %1

; *** Hace falta el disco siguiente
ChangeDiskTitle=El instalador necesita el disco siguiente
SelectDiskLabel2=Insertá el disco %1 y hacé clic en «Aceptar».%n%nSi los archivos están en otra carpeta que la de abajo, escribí la ruta correcta o hacé clic en «Buscar».
PathLabel=&Ruta:
FileNotInDir2=No se encontró el archivo «%1» en «%2». Insertá el disco correcto o elegí otra carpeta.
SelectDirectoryLabel=Indicá dónde está el disco siguiente.

; *** Durante la instalación
SetupAborted=La instalación no terminó.%n%nResolvé el problema y volvé a abrir el instalador.
AbortRetryIgnoreSelectAction=Elegí qué hacer
AbortRetryIgnoreRetry=&Reintentar
AbortRetryIgnoreIgnore=&Ignorar el error y seguir
AbortRetryIgnoreCancel=Cancelar la instalación
RetryCancelSelectAction=Elegí qué hacer
RetryCancelRetry=&Reintentar
RetryCancelCancel=Cancelar

; *** Estado de la instalación
StatusClosingApplications=Cerrando programas...
StatusCreateDirs=Creando carpetas...
StatusExtractFiles=Copiando archivos...
StatusDownloadFiles=Bajando archivos...
StatusCreateIcons=Creando accesos directos...
StatusCreateIniEntries=Creando entradas INI...
StatusCreateRegistryEntries=Guardando la configuración en el registro...
StatusRegisterFiles=Registrando archivos...
StatusSavingUninstall=Guardando lo necesario para desinstalar...
StatusRunProgram=Terminando la instalación...
StatusRestartingApplications=Volviendo a abrir los programas...
StatusRollback=Deshaciendo los cambios...

; *** Otros errores
ErrorInternal2=Error interno: %1
ErrorFunctionFailedNoCode=Falló %1
ErrorFunctionFailed=Falló %1; código %2
ErrorFunctionFailedWithMessage=Falló %1; código %2.%n%3
ErrorExecutingProgram=No se pudo abrir el archivo:%n%1

; *** Errores del registro
ErrorRegOpenKey=Error al abrir la clave del registro:%n%1\%2
ErrorRegCreateKey=Error al crear la clave del registro:%n%1\%2
ErrorRegWriteKey=Error al escribir la clave del registro:%n%1\%2

; *** Errores de INI
ErrorIniEntry=Error al crear una entrada INI en el archivo «%1».

; *** Errores al copiar archivos
FileAbortRetryIgnoreSkipNotRecommended=&Saltear este archivo (no recomendado)
FileAbortRetryIgnoreIgnoreNotRecommended=&Ignorar el error y seguir (no recomendado)
SourceIsCorrupted=El archivo de origen está dañado
SourceDoesntExist=El archivo de origen «%1» no existe
SourceVerificationFailed=Falló la verificación del archivo de origen: %1
VerificationSignatureDoesntExist=No existe el archivo de firma «%1»
VerificationSignatureInvalid=El archivo de firma «%1» no es válido
VerificationKeyNotFound=El archivo de firma «%1» usa una clave desconocida
VerificationFileNameIncorrect=El nombre del archivo no es correcto
VerificationFileTagIncorrect=La etiqueta del archivo no es correcta
VerificationFileSizeIncorrect=El tamaño del archivo no es correcto
VerificationFileHashIncorrect=El hash del archivo no es correcto
ExistingFileReadOnly2=No se puede reemplazar el archivo que ya está porque es de solo lectura.
ExistingFileReadOnlyRetry=&Quitar el atributo de solo lectura y reintentar
ExistingFileReadOnlyKeepExisting=&Dejar el archivo que ya está
ErrorReadingExistingDest=Hubo un error al leer el archivo que ya está:
FileExistsSelectAction=Elegí qué hacer
FileExists2=El archivo ya existe.
FileExistsOverwriteExisting=&Reemplazar el archivo que ya está
FileExistsKeepExisting=&Dejar el archivo que ya está
FileExistsOverwriteOrKeepAll=&Hacer lo mismo con los próximos conflictos
ExistingFileNewerSelectAction=Elegí qué hacer
ExistingFileNewer2=El archivo que ya está es más nuevo que el que se quiere instalar.
ExistingFileNewerOverwriteExisting=&Reemplazar el archivo que ya está
ExistingFileNewerKeepExisting=&Dejar el archivo que ya está (recomendado)
ExistingFileNewerOverwriteOrKeepAll=&Hacer lo mismo con los próximos conflictos
ErrorChangingAttr=Hubo un error al cambiar los atributos del archivo:
ErrorCreatingTemp=Hubo un error al crear un archivo en la carpeta de destino:
ErrorReadingSource=Hubo un error al leer el archivo de origen:
ErrorCopying=Hubo un error al copiar el archivo:
ErrorDownloading=Hubo un error al bajar un archivo:
ErrorExtracting=Hubo un error al extraer un archivo:
ErrorReplacingExistingFile=Hubo un error al reemplazar el archivo que ya está:
ErrorRestartReplace=Falló el reemplazo al reiniciar:
ErrorRenamingTemp=Hubo un error al cambiar el nombre de un archivo en la carpeta de destino:
ErrorRegisterServer=No se pudo registrar la DLL/OCX: %1
ErrorRegSvr32Failed=RegSvr32 falló con el código de salida %1
ErrorRegisterTypeLib=No se pudo registrar la biblioteca de tipos: %1

; *** Marcas del nombre en «Aplicaciones instaladas»
; used for example as 'My Program (32-bit)'
UninstallDisplayNameMark=%1 (%2)
; used for example as 'My Program (32-bit, All users)'
UninstallDisplayNameMarks=%1 (%2, %3)
UninstallDisplayNameMark32Bit=32 bits
UninstallDisplayNameMark64Bit=64 bits
UninstallDisplayNameMarkAllUsers=Todos los usuarios
UninstallDisplayNameMarkCurrentUser=Usuario actual

; *** Errores después de instalar
ErrorOpeningReadme=Hubo un error al abrir el archivo LÉAME.
ErrorRestartingComputer=El instalador no pudo reiniciar la computadora. Reiniciala vos.

; *** Desinstalador
UninstallNotFound=El archivo «%1» no existe. No se pudo desinstalar.
UninstallOpenError=No se pudo abrir el archivo «%1». No se pudo desinstalar.
UninstallUnsupportedVer=El registro de desinstalación «%1» tiene un formato que esta versión del desinstalador no reconoce. No se pudo desinstalar.
UninstallUnknownEntry=Se encontró una entrada desconocida (%1) en el registro de desinstalación
ConfirmUninstall=¿Querés desinstalar %1?%n%nTus firmas guardadas y tu configuración se conservan.
UninstallOnlyOnWin64=Este programa solo se puede desinstalar en Windows de 64 bits.
OnlyAdminCanUninstall=Este programa solo lo puede desinstalar un usuario administrador.
UninstallStatusLabel=Esperá mientras se desinstala %1 de tu computadora.
UninstalledAll=%1 se desinstaló. Tus firmas guardadas y tu configuración se conservan, por si lo volvés a instalar.
UninstalledMost=Terminó la desinstalación de %1.%n%nAlgunas cosas no se pudieron borrar; si querés, las podés borrar vos.
UninstalledAndNeedsRestart=Para terminar de desinstalar %1 hay que reiniciar la computadora.%n%n¿Querés reiniciarla ahora?
UninstallDataCorrupted=El archivo «%1» está dañado. No se puede desinstalar.

; *** Durante la desinstalación
ConfirmDeleteSharedFileTitle=¿Borrar el archivo compartido?
ConfirmDeleteSharedFile2=Según Windows, ningún otro programa usa este archivo compartido. ¿Querés borrarlo?%n%nSi lo borrás y algún programa lo usa, ese programa podría dejar de andar bien. Si no estás seguro, elegí «No»: dejar el archivo no hace ningún daño.
SharedFileNameLabel=Archivo:
SharedFileLocationLabel=Ubicación:
WizardUninstalling=Desinstalando
StatusUninstalling=Desinstalando %1...

; *** Motivos para frenar el apagado
ShutdownBlockReasonInstallingApp=Instalando %1.
ShutdownBlockReasonUninstallingApp=Desinstalando %1.

[CustomMessages]

NameAndVersion=%1 versión %2
AdditionalIcons=Accesos directos adicionales:
CreateDesktopIcon=Crear un acceso directo en el &escritorio
CreateQuickLaunchIcon=Crear un acceso directo en &Inicio rápido
ProgramOnTheWeb=%1 en la web
UninstallProgram=Desinstalar %1
LaunchProgram=Abrir %1
AssocFileExtension=&Asociar %1 con los archivos %2
AssocingFileExtension=Asociando %1 con los archivos %2...
AutoStartProgramGroupDescription=Inicio:
AutoStartProgram=Abrir %1 automáticamente
AddonHostProgramNotFound=No se encontró %1 en la carpeta elegida.%n%n¿Querés seguir igual?
