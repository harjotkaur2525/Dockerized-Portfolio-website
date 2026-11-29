# Portfolio image guide

This guide records the image assets currently referenced by the portfolio and the additional files needed to complete the Buddy and SafeWaste 2.0 galleries.

All paths below are relative to the `website/` directory unless stated otherwise.

## Already present in the portfolio branch

### SafeWaste AI screenshots

| File | Used for | Suggested caption |
|---|---|---|
| `screenshots/features.jpg` | Feature overview | Overview of the application's main capabilities |
| `screenshots/upload.png` | Image input | Uploading a biomedical-waste image for classification |
| `screenshots/predict.png` | Prediction result and homepage project card | Predicted waste category and model confidence |
| `screenshots/gradcam.jpg` | Explainability | Grad-CAM heatmap for inspecting model attention |
| `screenshots/low_confidence.png` | Confidence handling | Example of the low-confidence state |
| `screenshots/dashboard.png` | Analytics dashboard | Overview of recorded classification activity |
| `screenshots/doughnut_chart.jpg` | Category analytics | Distribution of recorded waste categories |
| `screenshots/report.jpg` | PDF reporting | Example report output |

### Architecture diagrams

| File | Correct project/use | Description |
|---|---|---|
| `architecture/workflow.png` | SafeWaste AI case study | Waste-image workflow: upload/camera capture, optional crop, preprocessing, ResNet-18 classification, confidence and Grad-CAM, result guidance, SQLite history and optional reporting |
| `architecture/system-architecture.png` | SafeWaste AI case study | Software architecture showing the client, Flask/Python web application, ResNet-18/PyTorch classification engine and SQLite history/feedback database |

**Important:** These two diagrams describe SafeWaste AI. They are not Buddy diagrams and do not represent the complete SafeWaste 2.0 hardware prototype. Buddy's workflow is described in text and illustrated with the Buddy interface screenshots below. SafeWaste 2.0's hardware/software sequence is currently described in text until a dedicated hardware block diagram is supplied.

## Buddy interface screenshots

The Buddy case-study page and project-card thumbnails now reference these exact filenames under `website/screenshots/`. These files were supplied as local filenames by the project owner, but were not yet present on the checked GitHub branch when the code was updated. Push the image files with these exact names to make them appear on the live page.

| Exact filename | Caption/role used on the portfolio |
|---|---|
| `buddy-signup.png` | Account sign-up — Buddy account-entry screen |
| `buddy-userdashboard.png` | User dashboard — dashboard for accessing projects and workspace; also used as the project-card thumbnail |
| `buddy-testproject.png` | Sample project — individual project workflow view |
| `buddy-youtube.png` | YouTube integration — connection or publishing workflow interface |

Keep the original aspect ratio. The gallery uses contained image fitting so interface screenshots are not cropped. Keep API keys, passwords, private user information and credentials out of screenshots.

## SafeWaste 2.0 hardware photographs still needed

The hardware case-study page currently uses labelled placeholders because hardware photographs were not present in the screenshots directory.

| Exact filename | What to photograph | Recommended size |
|---|---|---|
| `safewaste2-complete-prototype.jpg` | Full conveyor and segregation prototype, preferably from a clear front/three-quarter angle | 1800 × 1200 px |
| `safewaste2-esp32-wiring.jpg` | ESP32 board, wiring and power arrangement | 1600 × 1200 px |
| `safewaste2-servo-diverter.jpg` | MG996R servo and mechanical diverter in context | 1600 × 1200 px |
| `safewaste2-conveyor.jpg` | Conveyor belt and waste transport section | 1600 × 1200 px |
| `safewaste2-power-supply.jpg` | Buck converter and external servo power wiring | 1600 × 1200 px |

Use JPG or PNG. Prefer landscape photos with even lighting and enough detail to identify the components.

## Image presentation

- Case-study images use responsive widths and `object-fit: contain` where preserving the full screenshot or diagram matters.
- Each image has a descriptive alt attribute and a caption below it.
- Project-card thumbnails use a consistent crop so cards align in the grid.
- The hardware and Buddy placeholders are intentionally styled; they do not point to missing files.
- When adding new files, retain the exact filenames above so they can be connected to the case-study galleries without changing the layout.
