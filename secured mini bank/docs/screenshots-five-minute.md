# Five-minute recording: screenshot checklist

The narration script is in [`recording-guide.md`](recording-guide.md). Save the
seven report screenshots in `../report-latex/captures/` using the exact names
below. The report source automatically puts a file into its matching frame when
you compile it; if the file is missing, the labeled placeholder stays visible.

| Time | Screen to show | Save as | Capture cue |
| --- | --- | --- | --- |
| 0:00–0:30 | Project folders and secured bank overview | `01-deploiement.png` | Show Compose service states with the migration job completed. |
| 0:30–1:20 | Bank UI after Alice's one-cent transfer | `02-virement-interface.png` | Keep the updated balance and transaction history visible. |
| 1:20–2:10 | Integration test result | `03-tests-integration.png` | Show the command and full result, including skips or failures. |
| 2:10–2:40 | PostgreSQL role permissions | `04-permissions-base.png` | Show all three role checks without credentials. |
| 2:40–3:15 | Container hardening output | `07-durcissement-et-limite.png` | Show UID, CapEff, NoNewPrivs, Seccomp and the actual AppArmor label. |
| 3:15–4:15 | Kibana events and threshold alert | `05-kibana-evenements-alerte.png` | Use a time range containing the event timestamps; don't imply an old alert is new. |
| 4:15–4:45 | Monitoring counts and DevSecOps results | `06-devsecops.png` | Show real output and identify its collection date if it is archived. |
| 4:45–5:00 | Return to project status | No extra report image | State the remaining work shown in `STATUS.md`. |

## How to save the screenshots

1. Start the services and prepare the browser and terminal before recording.
2. Use your own operating-system screenshot tool. Capture the application or
   terminal content only; move the pointer to an unused corner or enable the
   recorder's hide-pointer option. Don't put passwords, cookies, keys, or the
   `secrets/` directory on screen.
3. Save each PNG directly in `secured mini bank/report-latex/captures/` with the
   exact filename in the table. The directory currently also has
   `captures/restitutions/`, which contains reconstructed evidence images from
   previous verification. Those are not screenshots and are not used by the
   report.
4. Open `rapport-minibank.tex` and compile it. Each real PNG replaces its named
   placeholder; any screenshot you have not taken remains a labeled placeholder.
5. Check the PDF pages at normal zoom for readability. The capture directory is
   ignored by Git, so add the final images explicitly only if you want them
   included in a commit.

## Current files

The report's diagram images are in `report-latex/schemas/`. The seven screen
captures listed above have not yet been supplied as genuine desktop screenshots.
The project folder already contains the narration script and the screenshot
checklist; no capture will appear in the report until you save a PNG under its
expected name and recompile.
