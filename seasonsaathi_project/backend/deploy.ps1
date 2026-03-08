Write-Host "🧹 Cleaning..." -ForegroundColor Yellow
Remove-Item -Recurse -Force package -ErrorAction SilentlyContinue
Remove-Item -Force backend.zip -ErrorAction SilentlyContinue

Write-Host "📦 Building Linux packages..." -ForegroundColor Yellow
docker run --rm `
  -v "${PWD}:/var/task" `
  public.ecr.aws/lambda/python:3.11 `
  bash -c "pip install -r /var/task/requirements.txt -t /var/task/package --no-cache-dir"

Write-Host "📁 Copying app files to ROOT of package..." -ForegroundColor Yellow
# Copy contents of app/ directly into package/ root — NOT into a subfolder
Copy-Item -Path app\* -Destination package\ -Recurse -Force

Write-Host "✅ Verify structure:" -ForegroundColor Green
Get-ChildItem package | Select-Object Name

Write-Host "🗜️ Zipping..." -ForegroundColor Yellow
cd package
powershell Compress-Archive -Path * -DestinationPath ..\backend.zip -Force
cd ..

Write-Host "✅ Zip ready: backend.zip" -ForegroundColor Green
Write-Host "👉 Now upload manually: Lambda Console → Code source → Upload from .zip" -ForegroundColor Yellow
Write-Host "👉 Then test: curl https://wcfqnnps4ck7dig2y3uesktoh40tkdre.lambda-url.eu-north-1.on.aws/health" -ForegroundColor Yellow
```

So your flow is:
```
.\deploy.ps1        ← builds zip (2 mins)
Upload zip manually ← 30 seconds in console
Test health URL     ← confirm working
