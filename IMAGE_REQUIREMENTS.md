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

| File | Used for | Suggested caption |
|---|---|---|
| `architecture/system-architecture.png` | SafeWaste 2.0 architecture section | Major system block diagram |
| `architecture/workflow.png` | Buddy workflow section and project card | Buddy workflow from video idea to export |

## Buddy screenshots still needed

The current branch contains the Buddy workflow diagram, but the following Buddy UI screenshots were not present in `website/screenshots/` when the project files were checked. Add these files to that folder to replace the styled placeholders on the Buddy case-study page.

| Exact filename | What to capture | Recommended size |
|---|---|---|
| `buddy-dashboard.png` | Main Buddy dashboard showing project list or overview | 1600 × 1000 px |
| `buddy-workspace.png` | An opened project workspace | 1600 × 1000 px |
| `buddy-script-editor.png` | Script generation and editing/version interface | 1600 × 1000 px |
| `buddy-video-preview.png` | Rendered video preview or composition workspace | 1600 × 1000 px |
| `buddy-exports.png` | Available export formats or completed export panel | 1600 × 1000 px |

Use PNG or high-quality JPG. Keep sensitive information, API keys, private user data and credentials out of screenshots.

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
