# ePlus AI Toolkit — Français

<!-- Source README.md git-blob: 9b187dc0004800a081d742991759567a6a0e8dcf -->

[English](README.md) · [Tiếng Việt](README.vi.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · **Français** · [Bahasa Indonesia](README.id.md) · [Filipino](README.fil.md) · [Русский](README.ru.md)

**Aperçu macOS :** la [version Mac](docs/MACOS-PREVIEW.md) implémente les étapes 0–4. Les étapes 2–5 peuvent entraîner de vrais frais et exigent une confirmation distincte ; la compatibilité des paiements avec un véritable Mac/MuMu reste non vérifiée.

> **Document de référence :** [README original en anglais](README.md). Cette version est rédigée en français pour faciliter la lecture, tout en conservant les commandes, les limites et les avertissements du projet. En cas de doute, reportez-vous au code et à la documentation d'origine.

**ePlus AI Toolkit** permet de consulter les offres Google AI Pro accessibles via Google One et Google Play sur un appareil Android. L'outil fonctionne sous **Windows, macOS et Linux** : vous le lancez depuis PowerShell sur Windows, ou Terminal (zsh/bash) sur Mac. L'interface Textual et les commandes utilisent le même moteur Python, ADB et Frida.

![Interface ePlus AI Toolkit](images/terminal-ui-overview.png)

*Dernière interface générée par la CI. [Voir toutes les captures du terminal](https://github.com/hoangsvit/google-ai/pull/123#issuecomment-7405691121). Les comptes, offres et résultats de paiement sont simulés ; aucun paiement réel n’a été effectué.*

> [!CAUTION]
> **Projet non officiel. Des frais peuvent s’appliquer.** Les étapes 2 à 4 du tableau de bord ouvrent la page de paiement Google Play pour une confirmation manuelle. L’ancienne interface Pro en ligne de commande (étapes 2–5) peut appuyer automatiquement sur **Subscribe** après ses vérifications. Contrôlez le compte, le montant dû aujourd’hui, le prix et la date de renouvellement dans Google Play. Une offre affichée ou un message de paiement ne suffit pas à confirmer un abonnement.

> [!NOTE]
> **Coût initial total — potentiellement limité à US$3.08 (taxes comprises).** Selon le responsable du projet, le coût initial de l’ensemble de la procédure pourrait être de seulement **US$3.08** si les modifications ultérieures n’entraînent aucuns frais supplémentaires. Le justificatif de l’abonnement initial **30 Go + Gmail Professional Add-on** indique US$0.89/mois + US$2.00/mois, auxquels s’ajoutent US$0.14 de taxe d’État et US$0.05 de taxe locale, soit **US$3.08/mois** pour cette formule initiale. Il s’agit de frais d’abonnement réels, et non d’une préautorisation ou du tarif de renouvellement de Google AI Ultra. Le justificatif concerne uniquement la formule initiale et ne prouve ni le coût ni le résultat des modifications suivantes. Les taxes, l’éligibilité, les frais supplémentaires et le tarif de renouvellement peuvent varier. Vérifiez chaque écran de paiement Google Play avant de confirmer. L’accès continu et les remboursements ne sont pas garantis.

## Avertissement et responsabilité

Ce projet est **indépendant, sans affiliation, parrainage ni approbation officielle** de Google, Google One, Google Play, NetEase ou MuMuPlayer. Le logiciel est fourni **en l'état**, sans garantie concernant les offres, les résultats d'abonnement ou la compatibilité. Utilisez-le uniquement sur vos appareils et comptes ou avec autorisation, conformément aux lois et conditions des plateformes. Consultez la [décharge complète (anglais)](DISCLAIMER.md) et les [précautions de sécurité](SECURITY.md).

## 1. Préparer votre environnement

**Suivez les instructions correspondant à votre système.** Sur Mac, vous n'avez pas besoin d'installer PowerShell.

| Élément | Windows | macOS | Linux |
| --- | --- | --- | --- |
| Terminal | **PowerShell 5.1 ou version ultérieure** | **Terminal**, avec zsh ou bash | **Terminal (sh/bash)**, sans PowerShell |
| Python | **3.10 ou version ultérieure** (commande `python`) | **3.10 ou version ultérieure** (`python3`) ; création d'un environnement local `.venv` | **3.10+** (`python3`), crée `.venv` |
| Git | Git pour Windows | Git via Xcode Command Line Tools ou Homebrew | Git via le gestionnaire de paquets |
| Android | Appareil ou émulateur rooté avec ADB ; la procédure Windows prend en charge **MuMuPlayer** | Android rooté ou émulateur compatible ; **MuMuPlayer Pro pour Mac** est une option Apple Silicon, pas Intel | Téléphone Android rooté par USB, un seul appareil ADB autorisé |
| Applications | Google Play Store et Google One, connectés au compte à vérifier | Ces mêmes applications sur l'appareil Android choisi | Google Play Store et Google One sur le téléphone |
| ADB | L'outil peut localiser ou télécharger Android SDK Platform-Tools | Installation séparée, par exemple `brew install android-platform-tools` ; vérification avec `adb devices` | Platform-Tools séparément ; `PATH` ou `ADB_PATH` |
| Frida | **16.5.9**, préparée si nécessaire sous Windows | **16.5.9** dans `.venv` ; compatibilité Android à vérifier | **16.5.9**, Android 16+ bloqué |
| Démarrage | `.\run-all.ps1` | `sh run-macos.sh` ou `ePlus-AI-Toolkit.command` | `sh run-linux.sh` |

Les deux systèmes nécessitent un environnement Android correctement configuré et auquel vous avez le droit d'accéder. Le code macOS couvre les étapes 0–4, mais **aucun paiement réel sur Mac/MuMu n'a encore été validé**. Consultez les guides [Windows](docs/INSTALLATION.md) et [macOS](docs/MACOS-PREVIEW.md).

### Prérequis sous Windows

- Windows avec **PowerShell 5.1+** et **Python 3.10+**.
- MuMuPlayer installé séparément, avec root et débogage ADB activés.
- Google Play Store et Google One installés sur Android et connectés au compte concerné.
- Une liaison ADB et une installation compatible de **Frida 16.5.9**. Le programme peut préparer ces outils, mais **il n'installe pas MuMuPlayer**.

### Étape 1 — Installer MuMuPlayer

Téléchargez la version Windows depuis le [site officiel de MuMuPlayer (NetEase)](https://www.mumuplayer.com/download/). Évitez les sites de téléchargement non officiels.

Lancez l'émulateur, activez root et ADB, puis vérifiez la présence de Google Play Store et de Google One. Connectez-vous au compte Google que vous souhaitez vérifier.

Pour un parcours illustré, consultez le [guide d'installation sur le Wiki GitHub](https://github.com/hoangsvit/google-ai/wiki/Install).

## 2. Télécharger et démarrer

Dans PowerShell :

```powershell
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
.\run-all.ps1
```

Pour une copie déjà téléchargée :

```powershell
git fetch origin
git switch main
git pull --ff-only origin main
.\run-all.ps1
```

La commande **sans arguments** ouvre l'interface Textual ; elle ne lance aucun achat automatiquement. Le programme peut installer/préparer Textual, ADB ou Frida si nécessaire. Il n'est généralement **pas nécessaire** de lancer `setup_env.py` au préalable. La préparation peut modifier l'émulateur, le proxy ou des paramètres réseau.

Si ADB est dans le PATH, vérifiez la connexion :

```powershell
adb devices
```

L'appareil doit être en état `device`, pas `offline` ni `unauthorized`. Voir le [guide de dépannage](docs/DETAILED-GUIDE.md).

### Si la version actuelle ne fonctionne pas

Si l'exécution de la dernière version du dépôt provoque des erreurs, vous pouvez essayer une **version déjà publiée** depuis [GitHub Releases](https://github.com/hoangsvit/google-ai/releases). Lisez les notes de version et téléchargez un paquet Windows **s'il est joint**. Si seul le téléchargement automatique **Source code (zip)** de GitHub est disponible, téléchargez le ZIP, décompressez-le, ouvrez PowerShell dans le dossier extrait puis exécutez :

```powershell
.\run-all.ps1
```

**Source code (zip) n'est ni un `.exe` compilé ni un programme d'installation.** Conservez cette version dans un **dossier séparé** pour ne pas écraser votre copie actuelle. Une ancienne version peut ne pas inclure les derniers correctifs ; Windows, Python, MuMuPlayer, ADB/Frida et les précautions de paiement restent nécessaires. Si le problème persiste, consultez le [dépannage](docs/DETAILED-GUIDE.md) ou [ouvrez une issue](https://github.com/hoangsvit/google-ai/issues).

## macOS — Installation et démarrage

Sous macOS, installez **Git**, **Python 3.10+** et **Android SDK Platform-Tools (ADB)** (Homebrew : `brew install android-platform-tools`). Connectez un Android rooté avec Google Play Store et Google One, ou un émulateur compatible. **MuMuPlayer Pro sur Mac nécessite Apple Silicon** ; un Mac Intel demande un autre environnement Android compatible.

Ouvrez le **Terminal** et exécutez :

```sh
git clone https://github.com/hoangsvit/google-ai.git
cd google-ai
adb devices
sh run-macos.sh
```

`sh run-macos.sh` ouvre l'interface Textual avec les **étapes 0–4**. `--check` contrôle l'environnement (et peut modifier les réglages), `--list` consulte seulement les offres, et `--step 2` présélectionne l'étape **sans payer automatiquement**. Les étapes 2–4 peuvent entraîner de vrais frais et nécessitent une confirmation individuelle. **Les paiements sur un vrai Mac/MuMu restent non vérifiés.** Consultez le [guide Mac détaillé](docs/MACOS-PREVIEW.md).

## Linux — Installation et démarrage

Sous Ubuntu x86_64, installez Git, Python 3.10 ou une version ultérieure avec `venv` et `pip`, ainsi qu’Android SDK Platform-Tools. Ajoutez `adb` au `PATH` ou indiquez le chemin de l’exécutable dans `ADB_PATH`. Branchez en USB un téléphone Android rooté équipé du Google Play Store et de Google One. Activez le débogage USB, déverrouillez le téléphone et autorisez la connexion. ADB doit afficher un seul appareil à l’état `device`.

```sh
git clone --branch main --single-branch https://github.com/hoangsvit/google-ai.git
cd google-ai
"${ADB_PATH:-adb}" devices
sh run-linux.sh
```

**Utilisez la branche `main` :** Après l'intégration Linux, clonez directement `main` avec la commande ci-dessus. Il n'est pas nécessaire de passer à une branche de développement ou de PR.

Utilisez une version qui contient `run-linux.sh`. Le script ouvre l’interface et installe les versions fixées de Textual et de Frida 16.5.9 dans un environnement local `.venv`. Si Ubuntu ne parvient pas à créer cet environnement, installez `python3-venv` ou le paquet venv correspondant à votre version de Python.

- `sh run-linux.sh --check` exécute l’étape 0 et peut modifier les réglages d’Android, de Frida ou du réseau.
- `sh run-linux.sh --list` exécute l’étape 1 pour afficher les offres sans lancer de paiement. Cette commande peut aussi préparer l’environnement Android.
- `sh run-linux.sh --step 3` ouvre les commandes avancées avec l’étape 3 sélectionnée. `sh run-linux.sh --sequence` ouvre le mode guidé à partir de l’étape 2. Aucune des deux commandes ne lance d’étape automatiquement.

**Android 16 et versions ultérieures.** Le script Linux s’arrête avant de configurer l’appareil, car Frida 16.5.9 est antérieur à la prise en charge d’Android 16. **Diagnose Android connection** permet toujours de vérifier la connexion USB.

**Les étapes 2–4 peuvent entraîner de vrais prélèvements sur Google Play.** Pour chacune, il faut une confirmation distincte, vérifier le compte Play actif et trouver l’offre correspondante. Avant de poursuivre, vérifiez l’abonnement et la date de renouvellement dans Google Play. Les paiements sous Linux sont testés par simulation. La validation complète sur un appareil réel reste à faire. [Installation sous Linux, dépannage USB et vérification](docs/LINUX.md).

## 3. Interface Textual

Lorsqu'une étape est en cours, les commandes **Check Device & Offers**, **Run** et les sélecteurs de mode ou d'étape sont désactivés pour éviter les exécutions simultanées. L'étape 0 peut modifier la configuration locale ; l'étape 1 ne déclenche pas de paiement, mais peut préparer ADB et Frida. Vérifiez le résultat dans Google Play avant de poursuivre avec **Next**. **Arrêter ou fermer l'outil n'annule pas une transaction déjà transmise.**

**Check Device & Offers** exécute **Step 1 — Available offers**, pour consulter les offres **sans déclencher de paiement**. Surveillez **Live Status** et **Debug** ; l'absence de nouveaux journaux pendant 30 secondes ne signifie pas forcément que l'outil est bloqué.

Dans le tableau de bord, **Check Device & Offers** effectue une seule consultation en lecture seule de `g1.30gb`, `g1.workspace_addon` et `g1.ai.pro`. La liste présente les abonnements mensuels payants à une seule phase tarifaire renvoyés par Google Play. Faites-la défiler pour les examiner. Utilisez **Stop check** ou Exit pour demander l’annulation. La présence d’un abonnement dans la liste ne confirme pas l’éligibilité et n’autorise aucun paiement. Voir [consultation des SKU](docs/SKU-EXPLORER.md).

Lorsque l’interface est inactive, l’outil vérifie les connexions ADB existantes environ toutes les cinq secondes. Si ADB ou l’appareil Android est introuvable, une fenêtre indique les vérifications à effectuer. La recherche continue automatiquement et l’état de l’appareil est mis à jour ; une reconnexion ne déverrouille pas à elle seule les étapes de paiement. La surveillance est suspendue pendant une étape ou l’affichage d’une autre boîte de dialogue. Elle n’installe ni ne connecte d’appareil en arrière-plan, même si `adb devices` peut démarrer le serveur ADB local.

Sous Windows, **Check Device & Offers** recherche ADB et tente, si nécessaire, de télécharger les Android SDK Platform-Tools officiels. Le téléchargement ou l’installation peut échouer : consultez **Debug** en cas d’erreur. Sous macOS, installez Platform-Tools selon les instructions pour Mac. Installez et démarrez MuMu séparément, activez root et le débogage ADB, puis connectez-vous à Google Play et à Google One.

### Choisir un forfait : Ultra ou Pro

Le tableau de bord comporte trois onglets : **Settings**, **Ultra** et **Pro**. Par défaut, **Ultra** propose un paiement groupé en une étape via la liste déroulante (`Ultra 30 TB · g1.ai.pro` ou `Ultra 20 TB · g1.20tb.v2`) et **Run this step**, tandis que **Legacy steps  +** affiche les trois étapes protégées du Plan A ([guide du lot Ultra en une étape](docs/ultra-bundle-checkout.md)). L’onglet **Pro** (**Scan and review Pro offers**) recherche les offres d’essai Pro à $0 et affiche les contrôles de sélection ; Continue demande l’ouverture du paiement sur Android, sans garantie de réussite.

> [!WARNING]
> **Avertissement de compatibilité Antigravity :** Des membres de la communauté signalent que l’essai Pro de 15 mois (`g1.2tb.ai.15months_eft`) pourrait limiter l’accès aux modèles avancés d’Antigravity. Google n’a pas confirmé de restriction propre à ce SKU. La compatibilité des autres essais n’est pas garantie ; vérifiez les avantages auprès des services officiels de Google.

Dans **Ultra** (flux direct par défaut), sélectionnez `Ultra 30 TB · g1.ai.pro` ou `Ultra 20 TB · g1.20tb.v2` puis **Run this step** pour vérifier le compte Google Play actif et interroger les 17 essais Pro plus le SKU Ultra choisi (en excluant les essais de 15 et 18 mois). Les essais à `$0` en première phase sont triés du plus court au plus long avec l’offre mensuelle payante Ultra en dernier avant la boîte de révision ; après **Continue**, le bouton affiche **Opening...** pendant l’ouverture d’un seul paiement Google Play. Dans **Pro**, sélectionnez **Run this step** à côté de **Scan and review Pro offers**, puis **All Offers** (par défaut), **Exclude 15-Month Offer** ou **Custom Selection**. Les filtres modifient la sélection à examiner. Le comportement de la sélection a été vérifié par des tests hors ligne, pas par des paiements sur de véritables appareils Android. Les offres affichées ne garantissent pas l’éligibilité. Utilisez **Continue** pour vérifier les offres éligibles et vous abonner via le service officiel.

L’état passe de **Ready** à **Scanning**, puis à **Review**. Continue demande l’ouverture du paiement sur Android, sans garantie de réussite. Un échec d’analyse ou d’ouverture du paiement affiche **Failed** ; une consultation Pro réussie sans offre affiche **Completed**. Appuyez sur Cancel ou Échap pour annuler et revenir à **Ready** sans démarrer de paiement. Continue est désactivé si aucune offre n’est sélectionnée. Completed indique une consultation Pro réussie sans offre ou une ouverture du paiement signalée. Aucun de ces résultats ne confirme l’activation de l’abonnement. Si le résultat est inconnu, vérifiez Google Play avant de réessayer.

| | **Ultra** | **Pro** |
|---|---|---|
| Onglet du tableau de bord | **Ultra** : lot par défaut en une étape (`30 TB` `g1.ai.pro` ou `20 TB` `g1.20tb.v2`), plus **Legacy steps  +** (étapes 2–4 dans la CLI/historique) | **Pro** : une étape, **Run this step** |
| Fonction | Regroupe les essais Pro à `$0` puis l’offre payante Ultra choisie en dernier ; **Legacy steps  +** part de **30 GB + Gmail Add-on**, remplace Gmail Add-on par **Ultra**, puis retire **30 GB** | Consulte les informations des offres Pro et affiche les contrôles de sélection |
| Somme nécessaire | Un vrai paiement d’abonnement. Le flux direct facture le tarif mensuel local Ultra du jour ; le lot initial Plan A documenté est de US$3.08, comme indiqué en haut de ce README | Google détermine le prix et les exigences de vérification de la carte ; consultez le paiement officiel |
| Avant le paiement | Approbation distincte (articles, montants et avertissements) pour chaque paiement | Affiche les offres observées avec Continue et Cancel ; Google One et Google Pay peuvent être fermés sur Android |
| Confirmation finale | Vous confirmez dans Google Play | Continue demande l’ouverture du paiement sur Android ; vérifiez les conditions réelles avant de confirmer. L’outil ne confirme pas automatiquement un abonnement |
| Compte | Lit le compte Play actif ; les étapes 3–4 du Plan A nécessitent un achat correspondant préalable | Google détermine l’éligibilité |
| Renouvellement | Selon Google Play | Consultez les conditions dans Google One / Google Play |
| Résultat | À vérifier dans Google Play | Vérifiez dans Google One ou les abonnements Google Play ; l’éligibilité n’est pas garantie |

Aucun des deux onglets ne garantit l’éligibilité, un abonnement gratuit ou un remboursement. Le flux Ultra en une étape et le procédé Pro n’ont pas été vérifiés sur de vrais appareils Windows, macOS ou Linux ni sur Google Play en production.

Utilisez **Settings** pour vérifier l’appareil et les offres, et **Pro** pour consulter les offres. Dans **Ultra**, la ligne de progression met en évidence l’étape en cours. La mention **Verified** s’affiche après votre confirmation dans Google Play. La version installée ou l’identifiant court du commit figure à côté du nom de l’outil. Vous pouvez comparer la version aux [versions publiées sur GitHub](https://github.com/hoangsvit/google-ai/releases). L’en-tête affiche aussi la date, l’heure locale et le décalage UTC. Dans la barre inférieure, **Debug**, **Run** et **Quit** sont à gauche. À droite, **Support** propose deux liens Telegram, **Announcements** pour les annonces et **Group Chat** pour le groupe de discussion. Au démarrage, **Settings** compare une copie Git à la branche `main` sur GitHub et une archive ZIP de publication à la dernière version stable. La vérification signale une mise à jour ou un historique divergent sans modifier les fichiers locaux. Une version publiée porte son numéro exact. Sur `main`, les commits qui suivent une publication affichent la version stable précédente suivie de l’identifiant du commit. Les autres copies sans tag utilisent le préfixe `dev-`.

Dans **Ultra**, choisissez `Ultra 30 TB · g1.ai.pro` ou `Ultra 20 TB · g1.20tb.v2` puis cliquez sur **Run this step** pour préparer le lot en une étape ([guide du lot Ultra](docs/ultra-bundle-checkout.md)). Pour utiliser plutôt le parcours Plan A en 3 étapes, ouvrez **Legacy steps  +**, choisissez l’étape 1, 2 ou 3 (étapes 2–4 dans la ligne de commande et l’historique) et cliquez sur **Run this step**. **Check Device & Offers** est facultatif. La fenêtre de confirmation affiche le profil Play actif. Utilisez **Choose account** pour indiquer un autre profil. L’outil vérifie l’appareil, le compte Play actif et l’offre avant d’ouvrir l’écran de paiement.

Vous pouvez lancer les étapes 2, 3 et 4 séparément. L’étape 3 requiert un achat **30 Go + option Gmail** sur le compte Play choisi. L’étape 4 requiert **30 Go + Ultra** et la suppression des 30 Go peut prendre effet au renouvellement. Le tableau de bord peut reconnaître un achat effectué hors de l’outil dans l’historique Google Play du compte sélectionné.

Consultez séparément **Due today**, **Upcoming charges** et la date de prise d’effet. Après avoir confirmé sur Google Play, cliquez sur **Check subscription**. Si le paiement est en attente, consultez l’état de la commande avant de réessayer.

Dans **Ultra** :

**Run this step** exécute uniquement l’étape sélectionnée. Si le lanceur ouvre le tableau de bord en mode guidé, **Start sequence** démarre la séquence à l’étape Ultra sélectionnée.

| Étape | Fonction | Risque |
| --- | --- | --- |
| **0 — Environment** | Diagnostic/préparation d'Android, ADB et Frida | Aucun paiement ; peut modifier les paramètres |
| **1 — Available offers** | Consultation des offres Google Play | Aucun paiement ; la préparation peut modifier l'environnement |
| **2 — Initial** | Souscrit au forfait de 30 Go et à l’option Gmail. | **Paiement réel possible** |
| **3 — Add Ultra** | Conserve 30 Go et remplace l’option Gmail par Ultra. | **Paiement réel possible** |
| **4 — Strip base** | Retire 30 Go et conserve Ultra. | **Paiement réel possible** |

Dans le TUI, **chaque étape de paiement exige une approbation distincte**. Même si un envoi de paiement est signalé, vérifiez le forfait actif, les frais et le renouvellement dans les [abonnements Google Play](https://play.google.com/store/account/subscriptions). Ne sélectionnez **Verified in Google Play → Next** que si vous avez confirmé personnellement la modification. L'outil **ne prouve pas à lui seul** l'activation.

**Arrêt/sortie :** **Stop check** pour les étapes 0–1 demande l'arrêt du processus local. Pendant l'analyse Ultra ou Pro, **Stop scan** arrête le processus de lecture (dans **Ultra**, **Stop scan** remplace **Run this step**, ou s'affiche dans **Live Status** si vous changez d'onglet ; dans **Pro**, il s'affiche dans **Live Status**). Une fois la révision approuvée, le bouton affiche **Opening...** et l'ouverture du paiement ne peut pas être interrompue. Pour les étapes 2–4, **Stop after this step** bloque les étapes suivantes, mais **n'interrompt pas de force un paiement en cours**. Pendant un paiement ou une ouverture Ultra/Pro, **Q / Exit** attend la fin de l'étape actuelle. **D** affiche/masque le journal technique ; **R** lance le mode choisi.

### Appareil, compte et historique

La carte Device affiche la version d’Android, le SDK, l’ABI et la connexion ADB lorsqu’ils sont disponibles; survolez-la pour voir tous les détails. **Choose account**, à côté de Account, liste les comptes connectés à Android. Sélectionnez le profil voulu dans Play Store et Google One, puis relancez l’étape voulue. L’outil utilise l’adresse du profil actif lorsque Play Store l’identifie explicitement.

**Live Status** affiche l’état et le temps écoulé. **Debug** ouvre le journal. **Run this step** lance l’étape sélectionnée.

Sous Windows, connectez uniquement l’instance MuMu voulue via ADB, puis ouvrez **Choose account**, puis sélectionnez **Remove account in Android**. Dans les paramètres Android, sélectionnez le compte et confirmez **Supprimer le compte**. Le compte et ses données synchronisées seront retirés de cette instance. Les abonnements se gèrent séparément dans Google Play. Revenez au tableau de bord, sélectionnez **Done managing**, puis lancez Step 1 pour le compte que vous souhaitez utiliser. Avec PowerShell, attendez la fin de l’étape en cours, fermez le tableau de bord, puis exécutez `.\run-all.ps1 -ManageAndroidAccounts -Serial <exact-adb-serial>` avec le numéro de série affiché par `adb devices`.

**Activity history** enregistre les débuts d’exécution, les résultats et l’action **Verified in Google Play → Next** dans `logs/stage-history/`. Au démarrage, le tableau de bord rétablit le dernier historique. Choisissez un compte pour voir le sien. **↺** marque une tentative précédente. Vérifiez l’abonnement dans Google Play.

L’avis s’affiche si aucun appareil Android n’est connecté à l’ouverture de l’outil ou si la connexion est perdue pendant que le tableau de bord est au repos. Une fois fermé, il ne réapparaît que si l’état de la connexion change.

La fenêtre de déconnexion propose **Retry connection**, qui affiche **Retrying…** et les secondes; **Got it** ferme la fenêtre. Sous Windows, l’outil tente de reconnecter l’émulateur local, également au lancement d’une étape sans appareil ADB connecté. Lors des consultations, une application qui ne démarre pas fait l’objet d’une seule tentative de redémarrage. Si elle échoue, fermez puis rouvrez MuMu, attendez le démarrage complet d’Android et relancez Step 1. Dans le tableau de bord sous Windows, les étapes 1 à 4 rouvrent Google Play Store et Google One avant de consulter les offres ou de modifier un abonnement. Dans **Settings**, **Reload** relance l’interface au repos avec le code local et crée une nouvelle session.

## 4. Ancienne ligne de commande

Utilisez le tableau de bord actuel. Les anciens scripts CLI peuvent déclencher automatiquement des transactions réelles.

## 5. Résultats et résolution des problèmes

- **MuMu/ADB introuvable :** vérifiez l'émulateur, root, l'autorisation ADB et l'état du périphérique.
- **Erreur Frida :** vérifiez les journaux, la version **16.5.9** et la compatibilité Android.
- **Aucune offre :** ouvrez Google One/Play Store et relancez **Step 1**.
- **Mauvais compte :** vérifiez le profil Google Play sans contourner le contrôle.
- **Paiement demandé :** ne signifie pas que l'abonnement a été activé ou prolongé ; vérifiez Google Play avant de réessayer.
- **Erreur de sécurité du paiement (ex. OR-REH-04) :** arrêtez les étapes de paiement et suivez les procédures officielles.

Les journaux se trouvent dans `logs/` et les rapports dans `ultra0-report/`. **Ne partagez pas de données non masquées contenant comptes, jetons ou informations de paiement.** Les tests automatisés de la CI utilisent des simulations et **ne vérifient aucun achat réel**. La compatibilité de paiement sur Mac/MuMu réel n'a pas été vérifiée.

Si l’outil signale qu’une application Android manque, sélectionnez **Open Google Play** pour ouvrir la fiche de Google One sur l’appareil. Installez ou activez l’application dans Google Play, ouvrez-la une fois, puis relancez Step 1. Si le Play Store est désactivé, réactivez-le dans les paramètres Android. Si l’émulateur ne dispose pas du Play Store, utilisez une image qui inclut Google Play.

## Assistance communautaire et projets associés

Si vous rencontrez des problèmes pour installer ou utiliser ePlus AI Toolkit, vous pouvez contacter la communauté et échanger des conseils sur la [publication d'assistance et de discussion Telegram d'ePlus](https://t.me/eplus_news/29). Pour les bugs reproductibles, vous pouvez aussi [ouvrir une issue GitHub](https://github.com/hoangsvit/google-ai/issues). **Ne publiez jamais de mots de passe, de codes OTP/2FA, de jetons d'offre ou d'achat, de journaux non anonymisés ou de données bancaires.** Il ne s'agit pas du support officiel de Google.

**Soutenez le projet avec les boosts Telegram :** Si ePlus AI Toolkit vous est utile et que vous disposez de Telegram Premium, vous pouvez utiliser un boost disponible pour [booster @eplus_news](https://t.me/eplus_news?boost). Votre soutien aide à débloquer davantage de fonctionnalités communautaires sur notre chaîne. Le boost est entièrement facultatif et n'affecte ni l'accès à l'outil, ni ses fonctionnalités, ni l'assistance.

**Vous n'êtes pas éligible à l'offre Google AI Pro ?** Vous pouvez découvrir un autre projet communautaire d'ePlus.DEV : [Muse Invite Hub](https://github.com/ePlus-DEV/muse-invite-hub), pour [rechercher ou partager des codes d'invitation Muse](https://muse.eplus.dev/). **Muse est un service distinct** : ses invitations **ne donnent pas accès à Google AI Pro et ne remplacent pas** un abonnement Google AI Pro. La disponibilité des codes et les conditions géographiques ou de compte peuvent varier.

## Organisation du dépôt

Les scripts de démarrage et les modules Python principaux restent à la racine du projet pour éviter de casser les instructions existantes. Sous Windows, utilisez `run-all.ps1` ; sur Mac, `run-macos.sh`.

| Fichier ou dossier | Utilité |
| --- | --- |
| `run-all.ps1` | Démarre l'interface Textual ou le mode CLI de Windows |
| `run-macos.sh`, `ePlus-AI-Toolkit.command`, `macos_runner.py` | Lance et pilote les étapes 0–4 sur Mac ; paiements réels non vérifiés |
| `tui.py`, `tui_core.py`, `ultra0.py`, `setup_env.py`, `device_selector.py`, `query_sku.py` | Modules Python actuellement utilisés |
| [`tools/windows/`](tools/windows/README.md) | Configuration manuelle facultative sous Windows |
| [`legacy/windows/`](legacy/windows/README.md) | Anciens scripts .bat ; certains utilisent `--force` pour ignorer la vérification du compte et peuvent provoquer de **vrais frais** |
| `scripts/`, `assets/` | Utilitaires et ressources Android/Frida |
| `tests/`, `.github/workflows/`, `docs/` | Tests, GitHub Actions et documentation |

## Documentation et contribution

[README anglais](README.md) · [Wiki Install](https://github.com/hoangsvit/google-ai/wiki/Install) · [Guide détaillé](docs/DETAILED-GUIDE.md) · [Étapes d'origine](docs/ORIGINAL-STEPS.md) · [Décharge](DISCLAIMER.md) · [Sécurité](SECURITY.md) · [Contribuer](CONTRIBUTING.md) · [Mentions légales](THIRD_PARTY_NOTICES.md)

Voir aussi [structure et maintenance](docs/PROJECT.md), [utilisation et CLI](docs/USAGE.md), [lot Ultra en une étape](docs/ultra-bundle-checkout.md), [essais Pro](docs/PRO-TRIALS.md), [sécurité des paiements](docs/SAFETY.md), [notes historiques](docs/AUTHOR-NOTES.md) et [consignes pour agents](AGENTS.md). GitHub Actions vérifie Python, PowerShell, Textual et Frida/Billing au moyen de simulations, **sans véritables paiements**. Des tests CI réussis ne garantissent ni la compatibilité avec votre appareil ni l'éligibilité de votre compte.

## Crédits

Merci à l'auteur d'origine, au mainteneur et à toutes les personnes qui contribuent. Consultez la [liste des crédits et des contributeurs](CONTRIBUTORS.md). La notice MIT d'origine est conservée dans [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) ; elle ne concède pas, à elle seule, de licence aux nouvelles contributions sans rapport.

[Centre de documentation](docs/README.md) · [Guide historique en français](docs/i18n/README.fr.md) · [Sécurité des paiements](docs/SAFETY.md)
