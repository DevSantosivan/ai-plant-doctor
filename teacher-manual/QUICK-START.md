# Quick start

Use Windows PowerShell, Node 24.15+ within major 24, and Python 3.12 for training. Keep this bundle available beside the manual. Start a new folder.

## Learn in order

Open [the teacher manual](AI-PLANT-DOCTOR-TEACHER-MANUAL.md). Each numbered source sheet is a complete file, ready to paste into a new file in your own project. For a second run, the included installer script performs the same file-by-file steps. Run these commands in PowerShell with the specified new destination.

~~~powershell
$source = Read-Host 'Paste the full path to the COMPLETE-SOURCE-CODE folder'
$project = Join-Path $HOME 'Documents\AI-PLANT-DOCTOR'
& "$source\Install-Lesson.ps1" -Lesson 2 -Project $project
& "$source\Install-Lesson.ps1" -Lesson 3 -Project $project -WithSamples
Set-Location $project
npm ci
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\training\requirements.txt
.\.venv\Scripts\python.exe .\training\classroom.py prepare .\classroom-photos
.\.venv\Scripts\python.exe .\training\lab_steps.py fit --epochs 3 --fine-tune-epochs 2
.\.venv\Scripts\python.exe .\training\lab_steps.py score
.\.venv\Scripts\python.exe .\training\lab_steps.py bundle
Copy-Item -LiteralPath "$source\QA\verify-model.mjs" -Destination .\scripts\
node .\scripts\verify-model.mjs
~~~

Then apply the UI stages in order. Stop each running server using Ctrl+C before restarting with changed files. For a fast pass straight to the final interface, apply 8, 9, 10, 11, 12 and 13 in order.

~~~powershell
foreach ($lesson in 8,9,10,11,12,13) {
  & "$source\Install-Lesson.ps1" -Lesson $lesson -Project $project
}
npm start
~~~

Open http://127.0.0.1:4200/. Wait for Ready for offline use before testing an offline reload. Webcams require loopback or trusted HTTPS. The small sample training route is for learning and may classify leaves weakly or return Rescan.

## Demonstration fallback

If there is insufficient time to train a stronger classroom model, preserve your own graph separately before switching. Use a **new demo project folder** and install Lesson 2 and stages 8–13 there. Create public/model and copy only model.json, weights.bin and report.json from REFERENCE-MODEL. Run npm ci and npm start from the demo folder. Its separately documented metrics are those of the reference app, and dry/wilted recognition remains weak.
