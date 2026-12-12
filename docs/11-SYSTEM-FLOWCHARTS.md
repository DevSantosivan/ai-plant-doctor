# 11 · Complete system flowcharts

Mermaid blocks ay text diagrams. If your Markdown viewer has no Mermaid support, mababasa pa rin ang labeled arrows at branches in source mode.

## 1 · Overall architecture

~~~mermaid
flowchart LR
  A["Publisher archives and Commons"] --> B["Python dataset and training"]
  B --> C["Frozen GraphModel, weights, report"]
  C --> D["Angular production build"]
  D --> E["Static host and service worker cache"]
  E --> F["Browser App and TFJS"]
  G["Camera or image file"] --> F
  F --> H["Prediction interface"]
  H --> I["IndexedDB tests"]
  I --> J["Results, CSV, print"]
~~~

## 2 · Reconstructed development procedure

~~~mermaid
flowchart TD
  A["Install Node and optional Python"] --> B["Create clean workspace and Angular config"]
  B --> C["npm ci and optional venv"]
  C --> D["Prepare labeled data and grouped splits"]
  D --> E["Train, validate, test and export"]
  E --> F["Load local TFJS model from Angular"]
  F --> G["Camera, crop, inference, prediction UI"]
  G --> H["Records, verification, IndexedDB"]
  H --> I["Service worker and web manifest"]
  I --> J["Production build and secure hosting"]
  J --> K["Load, cache, install and verify offline"]
  C --> L["Reuse already trained graph in public/model"]
  L --> F
~~~

## 3 · Dataset and training

~~~mermaid
flowchart TD
  A["Mendeley and Zenodo ZIPs; Commons API"] --> B["Label from publisher, expert rating or category"]
  B --> C["Pillow decode, orient, RGB, center fit, JPEG"]
  C --> D["pHash and group assignment"]
  D --> E["Train + eligible enrichment"]
  D --> F["Validation + Centella"]
  D --> G["Grouped test"]
  D --> H["Separate Commons challenge"]
  E --> I["Transfer head training"]
  I --> J["Attempt backbone fine-tuning"]
  F --> K["Pick best checkpoint by validation loss"]
  J --> K
  K --> L["Fit thresholds on validation"]
  F --> L
  K --> M["Frozen graph and evaluation"]
  L --> M
  G --> M
  H --> M
~~~

## 4 · Image processing

~~~mermaid
flowchart TB
  A["Prepared training JPG"] --> B["TF decode RGB and resize 128 by 128"]
  B --> C["Batch up to 24; training augmentations"]
  D["Browser camera or image"] --> E["Centered square Canvas 384 by 384"]
  E --> F["RGB pixels and bilinear resize 128 by 128"]
  F --> G["Float32 and batch dimension 1"]
  C --> H["Backbone internal rescaling and learned CNN features"]
  G --> H
  H --> I["Dense 3 and softmax"]
~~~

## 5 · Live camera prediction

~~~mermaid
flowchart TD
  A["Start camera"] --> B{"Permission and device available?"}
  B -- No --> C["Show error; upload available"]
  B -- Yes --> D["Assign stream to video and play"]
  D --> E["Capture center ROI when ready"]
  E --> F["TFJS three scores; keep last five"]
  F --> G{"Five frames available?"}
  G -- No --> E
  G -- Yes --> H["Average scores and threshold-classify"]
  H --> I{"At least four labels agree and newest matches?"}
  I -- Yes --> J["Show thresholded prediction"]
  I -- No --> K["Show Unable to classify"]
  J --> L["Schedule next scan with 220 ms delay"]
  K --> L
  L --> E
  D -. "Stop or leave" .-> M["Stop tracks, invalidate run, release timers"]
~~~

## 6 · Experiment recording

~~~mermaid
flowchart TD
  A["Record result"] --> B{"Sample and prediction eligible?"}
  B -- No --> C["Keep record disabled"]
  B -- Yes --> D["JPEG data URL + label + confidence + UTC date"]
  D --> E["IndexedDB add in transaction"]
  E --> F["Refresh results"]
  F --> G["Add observed class and notes"]
  G --> H["Correct or incorrect; verified-only accuracy"]
  F --> I["Search, filter and page display"]
  F --> J["Export CSV or print full report"]
~~~

## 7 · Offline startup and operation

~~~mermaid
flowchart TD
  A["Initial visit: localhost or HTTPS"] --> B["Serve production index and assets"]
  B --> C["Register Angular service worker"]
  C --> D["Prefetch app and graph to Cache Storage"]
  D --> E["Controlling worker and model loaded"]
  E --> F["Reload offline from same origin"]
  F --> G["TFJS loads cached graph and weights"]
  G --> H["Camera or file processed locally"]
  H --> I["Records persist independently in IndexedDB"]
~~~