# ePlus AI Toolkit — Español

<!-- Source README.md git-blob: 9b187dc0004800a081d742991759567a6a0e8dcf -->

[English](README.md) · [Tiếng Việt](README.vi.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Español** · [Français](README.fr.md) · [Bahasa Indonesia](README.id.md) · [Filipino](README.fil.md) · [Русский](README.ru.md)

**Vista previa de macOS:** la [versión para Mac](docs/MACOS-PREVIEW.md) implementa los pasos 0–4. Los pasos de pago 2–5 pueden generar cargos reales y requieren confirmación individual; el funcionamiento real con Mac/MuMu aún no se ha verificado.

> **Documento de referencia:** [README original en inglés](README.md). Esta versión está redactada en español para que resulte más fácil de seguir, sin cambiar las instrucciones técnicas ni las advertencias. Si encuentras alguna diferencia, consulta el código y la documentación original.

**ePlus AI Toolkit** permite consultar las ofertas de Google AI Pro disponibles a través de Google One y Google Play en un dispositivo Android. Funciona en **Windows, macOS y Linux**: en Windows se inicia desde PowerShell y en Mac desde Terminal (zsh/bash). Tanto la interfaz Textual como los comandos de terminal utilizan el mismo motor basado en Python, ADB y Frida.

![Interfaz de ePlus AI Toolkit](images/terminal-ui-overview.png)

*Última interfaz generada por CI. [Ver todas las capturas de terminal](https://github.com/hoangsvit/google-ai/pull/123#issuecomment-7405691121). Las cuentas, ofertas y resultados de pago son simulados; no se realizó ningún pago real.*

> [!CAUTION]
> **Proyecto no oficial. Pueden producirse cargos.** Los pasos 2–4 del panel abren el pago en Google Play para que lo confirmes. La antigua CLI de Pro (pasos 2–5) puede pulsar **Subscribe** automáticamente tras las comprobaciones. Verifica la cuenta, el importe de hoy, el precio de renovación y su fecha en Google Play. La lista de ofertas y los mensajes de pago por sí solos no confirman una suscripción.

> [!NOTE]
> **Coste inicial total — podría ser de solo US$3.08 (impuestos incluidos).** Según el responsable del proyecto, el proceso completo podría costar únicamente **US$3.08** inicialmente si los cambios posteriores no generan cargos adicionales. El recibo del paquete inicial **30 GB + Gmail Professional Add-on** indica US$0.89/mes + US$2.00/mes, más US$0.14 de impuesto estatal y US$0.05 de impuesto local, para un total de **US$3.08/mes** por ese paquete inicial. Es un cargo real de suscripción, no una retención de verificación ni el precio de renovación de Google AI Ultra. El recibo solo documenta el paquete inicial; no acredita los costes ni el resultado de los cambios posteriores. Los impuestos, la elegibilidad, los cargos adicionales y las renovaciones pueden variar. Revisa cada pantalla de pago de Google Play antes de confirmar. No se garantizan el acceso continuado ni los reembolsos.

## Descargo de responsabilidad

Este proyecto es **independiente y no está afiliado, patrocinado ni respaldado** por Google, Google One, Google Play, NetEase o MuMuPlayer. El software se ofrece **tal cual**, sin garantías de elegibilidad, resultado de suscripción o compatibilidad. Úsalo solo con cuentas y dispositivos propios o autorizados y respeta las leyes y condiciones de cada plataforma. Lee el [descargo completo (inglés)](DISCLAIMER.md) y las [precauciones de seguridad](SECURITY.md).

## 1. Preparar el entorno

**Sigue las instrucciones de tu sistema operativo.** En macOS no hace falta instalar PowerShell.

| Componente | Windows | macOS | Linux |
| --- | --- | --- | --- |
| Terminal | **PowerShell 5.1 o posterior** | **Terminal**, con zsh o bash | **Terminal (sh/bash)**, sin PowerShell |
| Python | **3.10 o posterior** (comando `python`) | **3.10 o posterior** (`python3`); se crea un entorno `.venv` local | **3.10+** (`python3`), crea `.venv` |
| Git | Git para Windows | Git mediante Xcode Command Line Tools o Homebrew | Git desde el gestor de paquetes |
| Android | Dispositivo o emulador con root y ADB; el proyecto contempla **MuMuPlayer para Windows** | Dispositivo Android con root o emulador compatible; **MuMuPlayer Pro para Mac** es una opción para equipos Apple Silicon, no para Intel | Teléfono Android rooteado por USB, un dispositivo ADB autorizado |
| Aplicaciones | Google Play Store y Google One, con la cuenta que quieres comprobar | Las mismas aplicaciones en el Android elegido | Google Play Store y Google One en el teléfono |
| ADB | El programa puede localizar o descargar Android SDK Platform-Tools | Debes instalarlo por separado, por ejemplo, con `brew install android-platform-tools`; compruébalo con `adb devices` | Platform-Tools por separado; `PATH` o `ADB_PATH` |
| Frida | **16.5.9**; la preparación de Windows puede configurarla | **16.5.9** en `.venv`; es necesario comprobar que sea compatible con Android | **16.5.9**, Android 16+ bloqueado |
| Inicio | `.\run-all.ps1` | `sh run-macos.sh` o `ePlus-AI-Toolkit.command` | `sh run-linux.sh` |

En ambos sistemas necesitas acceso autorizado a un entorno Android correctamente configurado. Aunque la implementación de macOS incluye los pasos 0–4, **no se ha probado un proceso de pago real en Mac/MuMu**. Consulta las guías de [Windows](docs/INSTALLATION.md) y [macOS](docs/MACOS-PREVIEW.md).

### Requisitos en Windows

- Windows con **PowerShell 5.1 o posterior** y **Python 3.10 o posterior**.
- MuMuPlayer instalado por tu cuenta, con root y depuración ADB activados.
- Google Play Store y Google One instalados y conectados a la cuenta que quieres consultar.
- Una conexión ADB y una versión de **Frida 16.5.9** compatible. La herramienta puede ayudarte a preparar estos componentes, pero **no instala MuMuPlayer**.

### Paso 1 — Instalar MuMuPlayer

Descarga la edición para Windows desde la [web oficial de MuMuPlayer (NetEase)](https://www.mumuplayer.com/download/). Evita los sitios de descargas no oficiales.

Inicia el emulador, activa root y ADB y verifica que Google Play Store y Google One estén disponibles. Después, inicia sesión en la cuenta de Google que vas a comprobar.

También puedes consultar la [guía ilustrada de instalación en GitHub Wiki](https://github.com/hoangsvit/google-ai/wiki/Install).

## 2. Descargar y ejecutar

En PowerShell:

```powershell
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
.\run-all.ps1
```

Si ya clonaste el repositorio:

```powershell
git fetch origin
git switch main
git pull --ff-only origin main
.\run-all.ps1
```

Al ejecutar **sin parámetros** se abre el panel Textual; no se inicia una compra automáticamente. Cuando sea necesario, el programa puede preparar Textual, ADB o Frida. Normalmente **no hace falta** ejecutar `setup_env.py` antes. La preparación puede modificar el emulador, el proxy o la configuración de red.

Si ADB está disponible en PATH, comprueba la conexión:

```powershell
adb devices
```

El estado debe ser `device`, no `offline` ni `unauthorized`. Más información en la [guía técnica](docs/DETAILED-GUIDE.md).

### Si la versión más reciente no funciona, prueba una versión publicada

Si la versión más reciente del repositorio falla, puedes probar **una versión publicada anteriormente** en [GitHub Releases](https://github.com/hoangsvit/google-ai/releases). Lee las notas y descarga el paquete de Windows **si está adjunto**. Si únicamente aparece el archivo automático **Source code (zip)** de GitHub, descárgalo, descomprímelo, abre PowerShell en la carpeta extraída y ejecuta:

```powershell
.\run-all.ps1
```

**Source code (zip) no es un `.exe` precompilado ni un instalador.** Guarda la versión publicada en **otra carpeta**, sin sobrescribir tu copia actual. Una versión anterior puede no contener las correcciones más recientes; siguen siendo necesarios Windows, Python, MuMuPlayer, ADB/Frida y las mismas precauciones sobre pagos. Si el problema continúa, consulta la [guía de solución de problemas](docs/DETAILED-GUIDE.md) o [abre una incidencia](https://github.com/hoangsvit/google-ai/issues).

## macOS — Instalación y ejecución

En macOS, instala **Git**, **Python 3.10+** y **Android SDK Platform-Tools (ADB)** (Homebrew: `brew install android-platform-tools`). Conecta un dispositivo Android con root, Google Play Store y Google One, o un emulador compatible. **MuMuPlayer Pro para Mac requiere Apple Silicon**; en Intel se necesita otro entorno Android compatible.

Abre **Terminal** y ejecuta:

```sh
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
adb devices
sh run-macos.sh
```

`sh run-macos.sh` abre el panel Textual con **pasos 0–4**. `--check` revisa el entorno (puede modificar ajustes), `--list` solo consulta ofertas y `--step 2` solo selecciona el paso, **sin pagar automáticamente**. Los pasos 2–4 pueden generar cargos reales y requieren aprobación individual. **Los pagos en un Mac/MuMu real aún no se han verificado.** Consulta la [guía Mac completa](docs/MACOS-PREVIEW.md).

## Linux — Instalación y ejecución

En Ubuntu x86_64, instala Git, Python 3.10 o posterior con `venv` y `pip`, y Android SDK Platform-Tools. Agrega `adb` a `PATH` o indica la ruta del ejecutable en `ADB_PATH`. Conecta por USB un teléfono Android con acceso root, Google Play Store y Google One. Activa la depuración USB, desbloquea el teléfono y autoriza la conexión. Comprueba que ADB muestre un solo dispositivo con estado `device`.

```sh
git clone --branch main --single-branch https://github.com/hoangsvit/google-ai.git
cd google-ai
"${ADB_PATH:-adb}" devices
sh run-linux.sh
```

**Usa la rama `main`:** Una vez fusionado el soporte de Linux, clona `main` directamente con el comando anterior. No necesitas cambiar a ramas de desarrollo ni a la rama de la PR.

Usa una versión que incluya `run-linux.sh`. El script abre el panel e instala las versiones fijadas de Textual y Frida 16.5.9 en un entorno local `.venv`. Si Ubuntu no puede crearlo, instala `python3-venv` o el paquete venv de tu versión de Python.

- `sh run-linux.sh --check` ejecuta el paso 0 y puede modificar ajustes de Android, Frida o la red.
- `sh run-linux.sh --list` ejecuta el paso 1 y lista las ofertas sin iniciar el pago, aunque puede preparar el entorno de Android.
- `sh run-linux.sh --step 3` abre los controles avanzados con el paso 3 seleccionado. `sh run-linux.sh --sequence` abre los controles guiados desde el paso 2. Ninguno inicia un paso automáticamente.

**Android 16 y versiones posteriores.** El script de Linux se detiene antes de configurar el dispositivo porque Frida 16.5.9 es anterior a la compatibilidad con Android 16. Puedes comprobar la conexión USB con **Diagnose Android connection**.

**Los pasos 2–4 pueden generar cargos reales en Google Play.** Cada uno requiere aprobación propia, la verificación de la cuenta activa de Play y una oferta que coincida. Antes de avanzar, verifica la suscripción y la fecha de renovación en Google Play. Los pagos en Linux se comprueban con simulaciones. Sigue pendiente la validación completa en un dispositivo real. [Instalación en Linux, solución de problemas de USB y verificación](docs/LINUX.md).

## 3. Usar el panel Textual

Mientras se ejecuta un paso, se desactivan **Check Device & Offers**, **Run** y los controles para cambiar de modo o de paso, de modo que no se inicien varias acciones a la vez. El paso 0 puede cambiar ajustes del equipo y el paso 1, aunque no realiza compras, puede preparar ADB/Frida. Antes de continuar con **Next**, comprueba el resultado en Google Play. **Detener o cerrar la aplicación no anula un pago ya enviado.**

**Check Device & Offers** ejecuta **Step 1 — Available offers**: consulta ofertas y **no inicia el pago**. Supervisa **Live Status** y **Debug**; 30 segundos sin nuevos mensajes no implican necesariamente un bloqueo.

En el panel, **Check Device & Offers** realiza una sola consulta de lectura de `g1.30gb`, `g1.workspace_addon` y `g1.ai.pro`. La lista muestra los planes mensuales de pago con una única fase de precio que devuelve Google Play. Desplázate por la lista para revisarlos. Usa **Stop check** o Exit para solicitar la cancelación. Que un plan aparezca en la lista no confirma la elegibilidad ni autoriza el pago. Consulta [inspección de SKU](docs/SKU-EXPLORER.md).

Mientras la interfaz está inactiva, la herramienta comprueba las conexiones ADB existentes aproximadamente cada cinco segundos. Si no encuentra ADB o el dispositivo Android, muestra una ventana con indicaciones. Sigue comprobando y actualiza el estado del dispositivo; reconectarlo no desbloquea por sí solo los pasos de pago. La supervisión se pausa durante un paso o mientras hay otros diálogos abiertos. No instala ni conecta dispositivos en segundo plano, aunque `adb devices` puede iniciar el servidor ADB local.

En Windows, al ejecutar **Check Device & Offers**, la herramienta busca ADB y, si hace falta, intenta descargar Android SDK Platform-Tools oficial. La descarga o instalación puede fallar; consulta **Debug** si ocurre. En macOS, instala Platform-Tools siguiendo las instrucciones para Mac. Instala e inicia MuMu por separado, activa root y la depuración ADB e inicia sesión en Google Play y Google One.

### Elegir plan: Ultra o Pro

El panel tiene tres pestañas: **Settings**, **Ultra** y **Pro**. De forma predeterminada, **Ultra** ofrece un paquete en un solo paso mediante el selector desplegable (`Ultra 30 TB · g1.ai.pro` o `Ultra 20 TB · g1.20tb.v2`) y **Run this step**, mientras que **Legacy steps  +** muestra el flujo protegido de tres pasos del Plan A ([guía del paquete Ultra en un solo paso](docs/ultra-bundle-checkout.md)). La pestaña **Pro** (**Scan and review Pro offers**) busca ofertas Pro gratuitas y muestra los controles de selección; Continue solicita abrir el pago en Android, sin garantía de éxito.

> [!WARNING]
> **Advertencia de compatibilidad con Antigravity:** La comunidad ha informado de que la prueba Pro de 15 meses (`g1.2tb.ai.15months_eft`) puede restringir el acceso a modelos avanzados de Antigravity. Google no ha confirmado una restricción específica para este SKU. Tampoco se garantiza la compatibilidad de otras pruebas; comprueba las ventajas en los servicios oficiales de Google.

En **Ultra** (flujo predeterminado en un paso), elige `Ultra 30 TB · g1.ai.pro` o `Ultra 20 TB · g1.20tb.v2` y selecciona **Run this step** para comprobar la cuenta activa de Google Play y consultar las 17 ofertas de prueba Pro más el SKU Ultra elegido (excluyendo las de 15 y 18 meses). Las pruebas con primera fase de `$0` se ordenan de menor a mayor duración y la oferta mensual de pago de Ultra va al final antes de abrir un diálogo de revisión; tras confirmar con **Continue**, el botón cambia a **Opening...** mientras solicita un único pago en Google Play. En **Pro**, selecciona **Run this step** junto a **Scan and review Pro offers** y elige **All Offers** (predeterminado), **Exclude 15-Month Offer** o **Custom Selection**. Los filtros cambian la selección de revisión. La selección se ha comprobado mediante pruebas sin conexión, no mediante pagos en dispositivos Android reales. Las ofertas mostradas no garantizan elegibilidad. Usa **Continue** para consultar y contratar una oferta elegible en el servicio oficial.

El estado cambia de **Ready** a **Scanning**, luego a **Review**. Continue solicita abrir el pago en Android, sin garantía de éxito. Un fallo de escaneo o de apertura del pago muestra **Failed**; una consulta Pro correcta sin ofertas muestra **Completed**. Pulsa Cancel o Esc para cancelar y volver a **Ready** sin iniciar el pago. Continue se desactiva si no hay ofertas seleccionadas. Completed indica una consulta Pro correcta sin ofertas o que se informó de la apertura del pago. Ninguno confirma la activación de la suscripción. Si el resultado es desconocido, comprueba Google Play antes de reintentar.

| | **Ultra** | **Pro** |
|---|---|---|
| Pestaña del panel | **Ultra**: paquete predeterminado en un paso (`30 TB` `g1.ai.pro` o `20 TB` `g1.20tb.v2`), además de **Legacy steps  +** (pasos 2–4 en la CLI/historial) | **Pro**: un paso, **Run this step** |
| Qué hace | El flujo directo agrupa pruebas Pro a `$0` y el SKU Ultra de pago al final; **Legacy steps  +** parte de **30 GB + Gmail Add-on**, sustituye Gmail Add-on por **Ultra** y después quita **30 GB** | Consulta información de ofertas Pro y muestra controles de selección |
| Dinero necesario | Un cargo de suscripción real. El flujo directo cobra hoy el precio mensual local de Ultra; el paquete inicial Plan A documentado es de US$3.08, como se indica al principio de este README | Google determina el precio y la verificación de la tarjeta; consulta el pago oficial |
| Antes del pago | Ventana de aprobación independiente (artículos, precios y advertencias) para cada pago | Muestra las ofertas observadas con Continue y Cancel; Google One y Google Pay pueden cerrarse en Android |
| Confirmación final | Confirmas en Google Play | Continue solicita abrir el pago en Android; comprueba las condiciones reales antes de confirmar. La herramienta no confirma automáticamente una suscripción |
| Cuenta | Lee la cuenta activa de Play; los pasos 3–4 del Plan A requieren una compra previa coincidente | Google determina la elegibilidad |
| Renovación | Según Google Play | Consulta las condiciones en Google One / Google Play |
| Resultado | Comprueba en Google Play | Verifica en Google One o las suscripciones de Google Play; la elegibilidad no está garantizada |

Ninguna pestaña garantiza elegibilidad, una suscripción gratuita ni un reembolso. El flujo directo de Ultra y el flujo Pro no se han verificado en dispositivos reales con Windows, macOS o Linux ni en Google Play real.

Consulta el dispositivo y las ofertas en **Settings**, y consulta las ofertas en **Pro**. La fila de progreso de **Ultra** destaca el paso en curso y muestra **Verified** cuando confirmas el resultado en Google Play. Junto al nombre de la herramienta figura la versión instalada o el identificador corto del commit. Puedes comparar la versión con las [publicaciones de GitHub](https://github.com/hoangsvit/google-ai/releases). La cabecera también muestra la fecha y la hora locales y el desfase UTC. En la parte izquierda de la barra inferior están **Debug**, **Run** y **Quit**. A la derecha, **Support** ofrece dos enlaces de Telegram: **Announcements** para los avisos y **Group Chat** para el grupo de conversación. Al iniciar, **Settings** compara las copias de Git con la rama `main` de GitHub y los ZIP de publicación con la última versión estable. El aviso indica si hay una actualización o si los historiales han divergido y deja intactos los archivos locales. Una publicación etiquetada muestra su versión exacta. En `main`, los cambios posteriores a una publicación muestran la última versión estable seguida del identificador del commit. Las demás copias sin etiqueta usan el prefijo `dev-`.

En la pestaña **Ultra**, selecciona `Ultra 30 TB · g1.ai.pro` o `Ultra 20 TB · g1.20tb.v2` y pulsa **Run this step** para preparar el paquete en un paso ([guía del paquete Ultra](docs/ultra-bundle-checkout.md)). Si prefieres los tres pasos del Plan A, despliega **Legacy steps  +**, elige el paso 1, 2 o 3 (pasos 2–4 en la línea de comandos y el historial) y selecciona **Run this step**. **Check Device & Offers** es opcional. La ventana de confirmación muestra el perfil activo de Play. Usa **Choose account** para indicar otro perfil. La herramienta comprueba el dispositivo, la cuenta activa de Play y la oferta antes de abrir la pantalla de pago.

Puedes ejecutar los pasos 2, 3 y 4 por separado. El paso 3 requiere una compra de **30 GB + complemento de Gmail** en la cuenta de Play elegida. El paso 4 requiere **30 GB + Ultra** y Play puede programar la retirada de los 30 GB para la renovación. El panel puede reconocer compras hechas fuera de la aplicación si coinciden con los registros de esa cuenta.

Revisa por separado **Due today**, **Upcoming charges** y la fecha de efecto. Tras confirmar en Google Play, pulsa **Check subscription**. Si el pago está pendiente, consulta el estado del pedido antes de repetirlo.

En **Ultra**:

**Run this step** ejecuta solo el paso seleccionado. Si el iniciador abre el panel en modo guiado, **Start sequence** inicia la secuencia en el paso de Ultra seleccionado.

| Paso | Función | Riesgo |
| --- | --- | --- |
| **0 — Environment** | Diagnóstico/preparación de Android, ADB y Frida | Sin compra; puede cambiar ajustes locales |
| **1 — Available offers** | Consulta de ofertas de Google Play | Sin compra; la preparación puede cambiar ajustes |
| **2 — Initial** | Suscribe 30 GB y el complemento de Gmail. | **Posible cargo real** |
| **3 — Add Ultra** | Conserva 30 GB y sustituye el complemento de Gmail por Ultra. | **Posible cargo real** |
| **4 — Strip base** | Quita 30 GB y conserva Ultra. | **Posible cargo real** |

El TUI exige **aprobación explícita por cada paso de pago**. Aunque aparezca un mensaje de pago enviado, comprueba el estado real, los cargos y la renovación en [Suscripciones de Google Play](https://play.google.com/store/account/subscriptions). Pulsa **Verified in Google Play → Next** solo si has confirmado personalmente el cambio. La herramienta **no puede demostrar por sí misma** la activación.

**Detener/salir:** **Stop check** en los pasos 0–1 solicita cancelar el proceso local. Durante el análisis previo en Ultra y Pro, **Stop scan** detiene el proceso de lectura (en **Ultra**, **Stop scan** reemplaza a **Run this step** o aparece en **Live Status** al cambiar de pestaña; en **Pro** aparece en **Live Status**). Tras aprobar la revisión, el botón muestra **Opening...** y no es posible interrumpir la apertura del pago. En los pasos 2–4, **Stop after this step** evita los pasos siguientes, pero **no fuerza la interrupción de un pago en curso**. **Q / Exit** espera a que acabe el paso de pago actual o la apertura del pago Ultra/Pro. **D** alterna los detalles; **R** inicia el modo seleccionado.

### Dispositivo, cuenta e historial

La tarjeta Device muestra la versión de Android, SDK, ABI y conexión ADB cuando están disponibles; sitúa el puntero encima para ver los datos completos. **Choose account**, junto a Account, enumera las cuentas iniciadas en Android. Selecciona el perfil correcto en Play Store y Google One y vuelve a intentar el paso elegido. El programa utiliza el correo del perfil activo cuando Play Store lo identifica explícitamente.

**Live Status** muestra el estado y el tiempo transcurrido. **Debug** abre el registro. **Run this step** ejecuta el paso seleccionado.

En Windows, conecta por ADB solo la instancia de MuMu que quieras usar y abre **Choose account** y selecciona **Remove account in Android**. En los ajustes de Android, selecciona la cuenta y confirma **Quitar cuenta**. Se quitarán la cuenta y sus datos sincronizados de esa instancia. Las suscripciones se gestionan por separado en Google Play. Vuelve al panel, selecciona **Done managing** y ejecuta Step 1 con la cuenta que quieras usar. Si prefieres PowerShell, espera a que termine el paso en curso, cierra el panel y ejecuta `.\run-all.ps1 -ManageAndroidAccounts -Serial <exact-adb-serial>` con el número de serie que muestra `adb devices`.

**Activity history** guarda inicios, resultados y la acción **Verified in Google Play → Next** en `logs/stage-history/`. Al abrir la aplicación se restaura el último historial y, al elegir una cuenta, se muestra el suyo. **↺** marca un intento anterior. Confirma los cambios en Google Play.

El aviso aparece si Android no está conectado al abrir la herramienta o si se pierde la conexión mientras el panel está inactivo. Una vez cerrado, vuelve a aparecer cuando cambia el estado de la conexión.

El aviso de desconexión incluye **Retry connection**, que muestra **Retrying…** y los segundos; **Got it** cierra el aviso. En Windows se intenta reconectar el emulador local, también al iniciar un paso sin dispositivos ADB conectados. Durante las consultas se intenta reiniciar una vez una aplicación que no arranca. Si falla, cierra MuMu, vuelve a abrirlo, espera a que Android termine de arrancar y repite Step 1. En el panel de Windows, los pasos 1–4 vuelven a abrir Google Play Store y Google One antes de consultar ofertas o iniciar un cambio de suscripción. En **Settings**, **Reload** reinicia la interfaz inactiva con el código local y crea una sesión nueva.

## 4. Línea de comandos anterior

Utiliza el panel actual. Los scripts CLI antiguos pueden iniciar transacciones reales automáticamente.

## 5. Resultados y solución de problemas

- **MuMu/ADB no detectado:** revisa el emulador, root, ADB y los permisos del dispositivo.
- **Error de Frida:** revisa los detalles y la compatibilidad de **16.5.9** con Android.
- **Sin ofertas:** abre Google One/Play Store y vuelve a ejecutar **Step 1**.
- **Cuenta incorrecta:** verifica el perfil de Google Play; no omitas la comprobación.
- **Pago solicitado:** no confirma una suscripción nueva ni una renovación; revisa Google Play antes de repetirlo.
- **Error de seguridad de pagos (por ejemplo OR-REH-04):** detén los pasos de pago y sigue el procedimiento oficial.

Los registros están en `logs/` y los informes en `ultra0-report/`. **No compartas archivos sin ocultar correos, tokens y datos de pago.** Las pruebas automáticas de CI se ejecutan con datos simulados y **no verifican compras reales**. 
Si la herramienta indica que falta una aplicación de Android, pulsa **Open Google Play** para abrir la ficha de Google One en el dispositivo. Instala o habilita la aplicación en Google Play, ábrela una vez y vuelve a ejecutar Step 1. Si Play Store está deshabilitada, actívala en los ajustes de Android. Si el emulador carece de Play Store, usa una imagen que incluya Google Play.

## Soporte comunitario y proyectos relacionados

Si tienes problemas para instalar o utilizar ePlus AI Toolkit, puedes contactar e intercambiar consejos con la comunidad en la [publicación de soporte y debate de ePlus en Telegram](https://t.me/eplus_news/29). Para errores reproducibles, también puedes [abrir un Issue en GitHub](https://github.com/hoangsvit/google-ai/issues). **No compartas contraseñas, códigos OTP/2FA, tokens de ofertas o compras, registros sin anonimizar ni datos de tarjetas.** No es un canal de soporte oficial de Google.

**Apoya el proyecto con los boosts de Telegram:** Si ePlus AI Toolkit te ha resultado útil y tienes Telegram Premium, considera utilizar uno de tus boosts disponibles para [impulsar @eplus_news](https://t.me/eplus_news?boost). Tu apoyo ayuda a desbloquear más funciones comunitarias en el canal. Es totalmente voluntario y no afecta al acceso a la herramienta, sus funciones ni al soporte.

**¿No puedes acceder a la oferta de Google AI Pro?** Puedes conocer otro proyecto comunitario de ePlus.DEV: [Muse Invite Hub](https://github.com/ePlus-DEV/muse-invite-hub), donde es posible [buscar o compartir códigos de invitación de Muse](https://muse.eplus.dev/). **Muse es un servicio distinto**: sus códigos **no activan ni sustituyen** una suscripción a Google AI Pro. La disponibilidad de los códigos y los requisitos de acceso pueden variar.

## Organización del repositorio

Los scripts de inicio y los módulos Python principales siguen en la carpeta raíz para que las instrucciones existentes continúen funcionando. En Windows, utiliza `run-all.ps1`; en macOS, `run-macos.sh`.

| Archivo o carpeta | Para qué sirve |
| --- | --- |
| `run-all.ps1` | Abre el panel Textual o el modo CLI de Windows |
| `run-macos.sh`, `ePlus-AI-Toolkit.command`, `macos_runner.py` | Inicio y ejecución de los pasos 0–4 en Mac; los pagos reales no se han verificado |
| `tui.py`, `tui_core.py`, `ultra0.py`, `setup_env.py`, `device_selector.py`, `query_sku.py` | Componentes Python que utiliza actualmente la herramienta |
| [`tools/windows/`](tools/windows/README.md) | Configuración manual opcional para Windows |
| [`legacy/windows/`](legacy/windows/README.md) | Archivos .bat antiguos; algunos usan `--force` para omitir la comprobación de cuenta y pueden provocar **cargos reales** |
| `scripts/`, `assets/` | Utilidades y recursos de Android/Frida |
| `tests/`, `.github/workflows/`, `docs/` | Pruebas, GitHub Actions y documentación |

## Documentación y colaboración

[README en inglés](README.md) · [Wiki de instalación](https://github.com/hoangsvit/google-ai/wiki/Install) · [Guía detallada](docs/DETAILED-GUIDE.md) · [Pasos originales](docs/ORIGINAL-STEPS.md) · [Descargo](DISCLAIMER.md) · [Seguridad](SECURITY.md) · [Contribuir](CONTRIBUTING.md) · [Avisos de terceros](THIRD_PARTY_NOTICES.md)

La documentación incluye [estructura del proyecto](docs/PROJECT.md), [uso del panel y CLI](docs/USAGE.md), [paquete Ultra en un paso](docs/ultra-bundle-checkout.md), [ofertas de prueba Pro](docs/PRO-TRIALS.md), [seguridad de facturación](docs/SAFETY.md), [notas del autor](docs/AUTHOR-NOTES.md) y [normas para agentes](AGENTS.md). GitHub Actions prueba Python, PowerShell, Textual y Frida/Billing mediante simulaciones, **sin transacciones reales**. Que las pruebas de CI pasen no garantiza la compatibilidad con tu dispositivo ni que tu cuenta cumpla los requisitos.

## Créditos

Gracias al autor original, al mantenedor y a todas las personas que contribuyen. Consulta la [lista de créditos y colaboradores](CONTRIBUTORS.md). El aviso MIT original se conserva en [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md); por sí solo no concede una licencia a contribuciones nuevas no relacionadas.

[Centro de documentación](docs/README.md) · [Guía histórica en español](docs/i18n/README.es.md) · [Seguridad de pagos](docs/SAFETY.md)
