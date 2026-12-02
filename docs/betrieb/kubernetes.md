---
title: Betrieb in Kubernetes
description: mandari mit Helm in einem Kubernetes-Cluster betreiben. Voraussetzungen, Installation, Migrationen, Worker, wichtige Werte, Aktualisieren, Sichern und Fehlersuche.
---

# Betrieb in Kubernetes

Für einen einzelnen Server ist [Docker Compose](index.md) der einfachere Weg. Kubernetes
lohnt sich, wenn Sie ohnehin einen Cluster betreiben, mehrere Instanzen der Anwendung
brauchen oder Datenbank und Cache als verwaltete Dienste nutzen wollen.

!!! note "Stand der Prüfung"
    Jede Nacht und bei jeder Änderung an Chart oder Installer installiert die CI mandari mit
    `./install-k8s.sh --unattended --minimal` in einen frischen k3s-Cluster (k3d, Traefik), aktualisiert
    die Installation ein zweites Mal und prüft: alle Pods bereit ohne Neustarts, `/health/ready/` über
    Service und Ingress, Worker, Ingestor, Webserver, Gotenberg, `manage.py doctor` und eine Sicherung.
    Dazu prüft sie das Chart statisch (`helm lint`, `helm template` für alle Werte-Dateien,
    `kubeconform`, Gleichstand der Roh-Manifeste und der Dienste aus Docker Compose mit dem Chart).
    Geprüft ist damit der Betrieb auf einem Knoten.

## Voraussetzungen

- Kubernetes 1.27 oder neuer, `kubectl` mit Zugriff auf den Cluster
- Eine Speicherklasse (`kubectl get storageclass`)
- Für den Zugriff aus dem Internet ein Ingress-Controller und cert-manager. Den Ingress-Controller
  erkennt der Installer (auf k3s das mitgelieferte Traefik, sonst die Standardklasse des Clusters;
  `--ingress-class` gibt sie vor), er installiert aber selbst keinen. cert-manager bietet er an,
  falls er fehlt.
- Helm 3, wird bei Bedarf nachinstalliert

Bedarf: etwa 4 GB Arbeitsspeicher mit Volltextsuche, rund 2 GB ohne.

## Installation

=== "Mit dem Installer"

    ```bash
    git clone https://github.com/mandariOSS/mandari.git
    cd mandari
    ./install-k8s.sh
    ```

    Der Installer fragt Domain, Namespace, Speicherklasse und Administrationskonto ab,
    prüft die Cluster-Bausteine, installiert das Chart und wartet, bis die Anwendung läuft.

=== "Ohne Rückfragen"

    ```bash
    ./install-k8s.sh --unattended \
      --domain ris.meine-kommune.de \
      --namespace mandari \
      --tag latest
    ```

=== "Direkt mit Helm"

    ```bash
    helm upgrade --install mandari deploy/kubernetes/helm/mandari \
      --namespace mandari --create-namespace \
      --set domain=ris.meine-kommune.de \
      --set adminUser.email=admin@meine-kommune.de \
      --set adminUser.password='EinLangesPasswort' \
      --wait --wait-for-jobs
    ```

=== "Ohne Helm"

    ```bash
    kubectl create namespace mandari
    # In deploy/kubernetes/manifests/mandari.yaml alle Werte "BITTE-ERSETZEN-*" und die
    # Domain anpassen (Werte unter data: sind Base64-kodiert), dann:
    kubectl kustomize deploy/kubernetes/manifests | kubectl apply -f -
    kubectl -n mandari apply -f deploy/kubernetes/manifests/job-migrate.yaml
    ```

    Die Manifeste sind aus dem Chart erzeugt. Für Updates ist Helm deutlich bequemer.

| Schalter des Installers | Wirkung |
|-------------------------|---------|
| `--unattended` | ohne Rückfragen, Werte aus den übrigen Schaltern |
| `--domain`, `--namespace`, `--release`, `--tag` | Domain, Namespace, Name des Helm-Release, Version aller drei Images |
| `--storage-class`, `--ingress-class` | Speicherklasse bzw. Ingress-Klasse vorgeben |
| `--minimal` | ohne Elasticsearch |
| `--with-website`, `--website-host <host>` | Website mitinstallieren, auf Wunsch unter eigenem Hostnamen |
| `--values <datei>` | eigene Werte für das Chart, mehrfach möglich; die Schalter oben gehen vor |
| `--dry-run` | nur die Manifeste zeigen |
| `--uninstall` | Release entfernen (siehe [Deinstallieren](#deinstallieren)) |

## Migrationen

Wie `update.sh` bei Docker Compose läuft die Migration in zwei Schritten:

| Wann | Job | Inhalt |
|------|-----|--------|
| Installation | `mandari-migrate` | `migrate`, Rollen, Suchindex, Administrationskonto, Website-Migrationen |
| Upgrade, vorher | `mandari-migrate-pre` | verträgliche Migrationen (`safemigrate`), Website-Migrationen |
| Upgrade, nachher | `mandari-migrate-post` | übrige Migrationen, Rollen, Suchindex, Administrationskonto |

Anwendung, Worker und Ingestor warten in einem Init-Container (`wait-for-schema`), bis alle Migrationen eingespielt sind, die vor dem Ausrollen laufen dürfen. So startet nichts gegen ein zu altes Schema, auch nicht bei der Erstinstallation mit `--wait`.

## Worker

Wie in Docker Compose laufen Ereignisse, Aufträge und alle [Zeitpläne](cron.md) in eigenen Deployments aus dem Anwendungs-Image, mit derselben Umgebung wie die Anwendung:

| Deployment | Aufgabe | Speichergrenze |
|------------|---------|----------------|
| `mandari-worker` | alle Rollen, Warteschlangen `default`, `mail`, `index`, `adapter` und `text` (erste Stufe der Texterkennung, drei Plätze über `worker.concurrency`) | 1Gi |
| `mandari-worker-heavy` | Texterkennung und KI (`ocr`, `ai`), abschaltbar mit `worker.heavy.enabled: false` | 3Gi |
| `mandari-worker-live` | Live-Übertragungen (`live`), abschaltbar mit `worker.live.enabled: false` | 512Mi |

Ist ein eigener Worker abgeschaltet, bedient der Hauptworker dessen Warteschlangen mit. `values-minimal.yaml` arbeitet so mit einem einzigen Worker. Start- und Liveness-Probe fragen `/health` auf Port 9091 ab; hängt eine Rolle länger als fünf Minuten, startet Kubernetes den Pod neu. Mehrere Repliken teilen sich die Arbeit ohne Doppelläufe.

## Webserver vor der Anwendung

Wie Caddy in Docker Compose sitzt im Pod der Anwendung ein Webserver (Container `proxy`, ab Werk an). Er sperrt
offensichtliche Scanner-Anfragen (`/.env`, `*.php`, `/wp-*` …) mit 404, bevor sie einen Anwendungsprozess belegen,
setzt die Sicherheits-Header (`Permissions-Policy`, Ersatz-CSP, HSTS bei TLS) und komprimiert. Das gilt unabhängig
vom Ingress-Controller; TLS endet weiter am Ingress. Mit `proxy.fileAccel: true` liefert er Dokumente aus der Ablage
selbst aus.

`proxy.trustedProxies` nennt die Adressen des Ingress-Controllers, deren `X-Forwarded-For` und `X-Forwarded-Proto`
gelten (Vorgabe: private Netze und `100.64.0.0/10`). Liegt der Ingress außerhalb dieser Netze, erscheinen sonst alle
Anfragen mit seiner Adresse (Drosselung, Anmeldesperren) und als `http`.

## Nach der Installation

Die Domain muss auf den Ingress-Controller zeigen:

```bash
kubectl -n mandari get ingress mandari
```

**Zugangsdaten sichern.** Beim ersten Installieren erzeugt das Chart Schlüssel und
Passwörter; bei Upgrades bleiben sie erhalten.

```bash
kubectl -n mandari get secret mandari-secrets -o yaml > mandari-secrets-backup.yaml
```

!!! warning "Verschlüsselungsschlüssel"
    Der Eintrag `encryption-key` verschlüsselt Fachdaten wie Protokolle, Anträge und
    personenbezogene Felder. Geht er verloren, sind diese Daten unwiederbringlich
    unlesbar. Die Sicherung gehört in einen Passwortspeicher, nicht in die
    Versionsverwaltung. Der Schlüssel ist Base64 von genau 32 zufälligen Bytes
    (`openssl rand -base64 32`); das Chart prüft das Format.

## Wichtige Werte

| Wert | Vorgabe | Bedeutung |
|------|---------|-----------|
| `domain` | – | Adresse der Installation, Pflichtangabe |
| `image.tag` | `latest` | Version aller drei Images; im Betrieb fest setzen |
| `app.replicas` | `1` | Mehr als eine Instanz braucht `persistence.accessMode: ReadWriteMany` |
| `app.extraEnv`, `app.extraEnvFromSecret` | – | weitere [Umgebungsvariablen](konfiguration.md) für Anwendung und Worker |
| `postgres.enabled` | `true` | Auf `false` bei verwalteter Datenbank, dann `externalDatabase.url` setzen |
| `redis.enabled` | `true` | Analog mit `externalRedis.url` |
| `elasticsearch.enabled` | `true` | Aus: Suche läuft über die Datenbank, spart etwa 2 GB Arbeitsspeicher; die Bereitschaft hängt dann nicht am Suchindex |
| `postgres.settings` | wie Docker Compose | Grundeinstellungen der mitgelieferten Datenbank (`shared_buffers`, `work_mem`, `max_connections`, `temp_file_limit` …), ausgelegt auf 1 GB; eine Änderung startet die Datenbank neu und geht Werten aus `ALTER SYSTEM` vor |
| `proxy.enabled`, `proxy.fileAccel`, `proxy.trustedProxies` | `true`, `false`, private Netze | Webserver vor der Anwendung (siehe oben) |
| `gotenberg.enabled` | `false` | PDF der Dokumente über Chromium wie das Compose-Profil `pdf` |
| `backup.enabled`, `backup.time`, `backup.keepDays` | `true`, `02:15` (UTC), `7` | Tägliche Sicherung der Datenbank (siehe [Sichern](#sichern)) |
| `website.enabled`, `website.host` | `false`, leer | Website mitinstallieren; ohne eigenen Hostnamen nur clusterintern erreichbar |
| `ingress.className` | leer | Leer = Standard-Ingress-Klasse des Clusters (k3s: `traefik`) |
| `ingestor.syncInterval` | `15` | Grundtakt des Abgleichs je Quelle werktags 7 bis 19 Uhr in Minuten; sonst stündlich, am Wochenende alle 2 Stunden |
| `ingestor.fullSyncHour`, `ingestor.concurrent` | `3`, `10` | Beginn des nächtlichen Fensters für Vollabgleiche, gleichzeitige Anfragen je Lauf |
| `ingestor.extraEnv` | – | Umgebungsvariablen nur für den Ingestor |
| `worker.enabled`, `worker.replicas` | `true`, `1` | Worker für Ereignisse, Aufträge und Zeitpläne |
| `worker.queues`, `worker.concurrency` | `default,mail,index,adapter,text`, `text=3` | Warteschlangen des Hauptworkers und Plätze der ersten Stufe der Texterkennung; ohne `text` plant die Anwendung alles in `ocr` ein |
| `worker.heavy.enabled`, `worker.live.enabled` | `true`, `true` | eigene Worker für Texterkennung und KI bzw. Live-Übertragungen |
| `worker.heavy.concurrency` | `ocr=1` | Plätze der Texterkennung aus dem Bild; mehr nur mit mehr Speicher |
| `worker.affinity` | `{}` | z. B. `podAffinity` zur Anwendung bei `ReadWriteOnce` (siehe [Skalieren](#skalieren)) |
| `files.textExtractionRunner` | `ingestor` | Wer den Text der Dokumente erkennt; `worker` braucht zusätzlich `TASKS_BACKEND=journal` in `app.extraEnv` |
| `events.producers`, `events.changesFeed` | `false` | Ereignisse zum RIS-Bestand bzw. Änderungsfeed einschalten (siehe unten) |
| `events.journalPurge`, `events.journalRetentionDays` | `false`, `90` | Journal der Ereignistechnik täglich nach Frist aufräumen (`EVENTS_JOURNAL_PURGE_ENABLED`); vorher `manage.py events_purge --dry-run` prüfen |
| `events.workerPushUrl` | leer | „Worker lebt“ an die Statusseite melden (`WORKER_PUSH_URL`); das Token `WORKER_PUSH_TOKEN` über `app.extraEnvFromSecret` |
| `events.redactNeutralize` | `false` | personenbezogene Nutzlasten im Journal nach einem Löschereignis leeren (`EVENTS_REDACT_NEUTRALIZE`) |
| `liveStreams.enabled` | `false` | Live-Übertragungen (`LIVE_UEBERTRAGUNG_AKTIV`) |
| `mail.fromEmail`, `mail.messageIdDomain` | leer | Absender und Domain für Message-ID und EHLO |
| `persistence.files.size` | `50Gi` | Heruntergeladene Dokumente; wächst mit der Zahl der Kommunen |
| `secrets.existingSecret` | leer | eigenes Secret statt erzeugter Schlüssel |
| `logging.format` | `json` | Siehe [Logging und Tracing](logging-tracing.md) |
| `tracing.otlpEndpoint` | leer | Gesetzt: OpenTelemetry aktiv |
| `networkPolicy.enabled` | `true` | Datenbank, Cache, Suchindex und Gotenberg nehmen nur Verbindungen aus dieser Installation an (braucht ein Netz-Plugin, das NetworkPolicy durchsetzt) |

Vollständige Liste im Chart unter `deploy/kubernetes/helm/mandari/values.yaml`, Beschreibung in `deploy/kubernetes/README.md`. Vorlagen für kleine und große Installationen liegen als `values-minimal.yaml` und `values-production.yaml` daneben.

**Ereignistechnik einschalten:** erst `events.producers` (Ereignisse zum RIS-Bestand), danach `events.changesFeed` (Änderungsfeed und Snapshot). Beides erst, wenn der Worker läuft (`kubectl -n mandari get pods -l app.kubernetes.io/component=worker`).

## Aktualisieren

Die Migrationen laufen vor und nach dem Ausrollen von selbst (siehe [Migrationen](#migrationen)):

```bash
helm upgrade mandari deploy/kubernetes/helm/mandari -n mandari \
  --reset-then-reuse-values --set image.tag=v0.12.0 --wait --wait-for-jobs
```

`--reset-then-reuse-values` (Helm 3.14 oder neuer) übernimmt neue Standardwerte des Charts und behält Ihre eigenen Werte.

!!! warning "Upgrade auf Chart 1.2.0"
    Die Datenbank startet einmal neu (neue Grundeinstellungen), und der Service der Anwendung zeigt danach auf
    den Webserver im Pod: bis der neue Pod bereit ist, ist die Anwendung kurz nicht erreichbar. Wer Werte mit
    `ALTER SYSTEM` gesetzt hat, prüft sie vorher (`SELECT name, setting, source FROM pg_settings WHERE source <>
    'default'`) und übernimmt sie in `postgres.settings`. `HEALTH_READY_OPTIONAL`, `GOTENBERG_URL` und
    `FILE_ACCEL_REDIRECT` setzt das Chart jetzt selbst; eigene Einträge in `app.extraEnv` dafür entfernen.

## Skalieren

Mehr Instanzen der Anwendung bekommen Sie über `app.replicas`, je Pod ein Prozess; `APP_PROCESSES` aus Docker Compose bleibt im Chart ungesetzt. Einen PgBouncer bringt das Chart nicht mit, und `DATABASE_URL` gilt dort für Anwendung, Worker, Ingestor und Migrations-Jobs zugleich. Mehr Repliken der Anwendung brauchen eine Speicherklasse mit `ReadWriteMany` (zum Beispiel NFS, CephFS, Longhorn). Der Ingestor bleibt bei einer Instanz, damit Quellen nicht doppelt abgefragt werden. Die Worker binden `media` und `files` ein wie die Anwendung: Mit `ReadWriteOnce` (Standard) müssen auf einem Cluster mit mehreren Knoten Anwendung, Ingestor und Worker auf demselben Knoten laufen, sonst bleibt ein Pod mit „Multi-Attach“ hängen. Dafür `worker.affinity` und `app.affinity` auf denselben Knoten legen oder `ReadWriteMany` verwenden.

## Sichern

Das Deployment `mandari-backup` sichert die Datenbank jeden Tag um `backup.time` (UTC) mit `pg_dump` in das Volume
`mandari-backup` und löscht Sicherungen, die älter als `backup.keepDays` Tage sind. Ist die letzte gelungene
Sicherung älter als 26 Stunden, meldet sich der Pod nicht bereit (`kubectl -n mandari get pods`). Mit verwalteter
Datenbank (`values-production.yaml`) ist die Sicherung aus; wer sie dort will, setzt `backup.image` passend zur
Version des Servers.

```bash
# Sicherung jetzt und Bestand ansehen
kubectl -n mandari exec deploy/mandari-backup -- sh /skripte/sichern.sh
kubectl -n mandari exec deploy/mandari-backup -- ls -lh /backup

# Zurückspielen: Anwendung, Worker und Ingestor anhalten, einspielen, Repliken wiederherstellen
kubectl -n mandari scale deploy mandari mandari-worker mandari-worker-heavy mandari-worker-live mandari-ingestor --replicas=0
kubectl -n mandari exec -it deploy/mandari-backup -- sh -c \
  'pg_restore --clean --if-exists --no-owner -d "$DATABASE_URL" /backup/mandari-<zeitpunkt>.dump'
helm upgrade mandari deploy/kubernetes/helm/mandari -n mandari --reset-then-reuse-values
```

Das Volume liegt im Cluster: Es gehört in die Sicherung des Clusters (z. B. Velero) oder wird regelmäßig nach außen
kopiert. Die Volumes `mandari-media` (Logos, Uploads) und `mandari-files` (Dokumente, lassen sich neu abrufen)
ebenso. Dazu gehört die Sicherung des Secrets (siehe oben). Siehe auch [Updates und Backups](updates-backups.md).

## Fehlersuche

| Beobachtung | Ursache und Abhilfe |
|---|---|
| Pods bleiben `Pending` | Keine passende Speicherklasse oder zu wenig Ressourcen: `kubectl -n mandari describe pod <name>` |
| Pods bleiben in `Init:0/1` | Sie warten auf das Schema: `kubectl -n mandari logs <pod> -c wait-for-schema`, dann den Migrations-Job prüfen |
| Migrations-Job schlägt fehl | Datenbank nicht erreichbar oder Zugangsdaten passen nicht: `kubectl -n mandari logs job/mandari-migrate --all-containers` |
| Website-Migration scheitert („database … does not exist“) | Der mitgelieferte Postgres legt `mandari_website` nur beim ersten Start an. Nachträglich: `kubectl -n mandari exec statefulset/mandari-postgres -- createdb -U mandari mandari_website` |
| Anwendung startet nicht (`CrashLoopBackOff`) | Meist die Datenbankverbindung: `kubectl -n mandari logs deploy/mandari` |
| Kein Zertifikat | cert-manager oder ClusterIssuer fehlt: `kubectl describe certificate -n mandari` |
| 502 vom Ingress | Anwendung noch nicht bereit: `kubectl -n mandari get pods` |
| Elasticsearch startet nicht | Zu wenig Arbeitsspeicher: `elasticsearch.javaOpts` senken oder abschalten |
| `mandari-backup` nicht bereit | Die letzte Sicherung scheiterte oder ist älter als 26 Stunden: `kubectl -n mandari logs deploy/mandari-backup` |
| Alle Anfragen mit derselben Adresse im Protokoll | Der Ingress liegt außerhalb von `proxy.trustedProxies`: sein Netz dort eintragen |

Logs der Dienste:

```bash
kubectl -n mandari logs -f deploy/mandari -c mandari
kubectl -n mandari logs -f deploy/mandari -c proxy
kubectl -n mandari logs -f deploy/mandari-ingestor
kubectl -n mandari logs -f deploy/mandari-worker
kubectl -n mandari logs -f deploy/mandari-worker-heavy
kubectl -n mandari logs -f deploy/mandari-worker-live
kubectl -n mandari logs -f deploy/mandari-backup
```

Alle Integrationen auf einmal prüfen (Mailserver, Objektspeicher, Suchindex, Worker, KI, Geodienste):

```bash
kubectl -n mandari exec deploy/mandari -c mandari -- python manage.py doctor
```

Ohne Ingress erreichen Sie die Installation direkt:

```bash
kubectl -n mandari port-forward svc/mandari 8080:80
```

## Deinstallieren

```bash
./install-k8s.sh --uninstall --namespace mandari
```

Daten und Zugangsdaten bleiben absichtlich erhalten. Vollständig entfernen, nicht
umkehrbar:

```bash
kubectl delete namespace mandari
```
