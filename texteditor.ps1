# TextEditor PowerShell launcher script
# Save this as texteditor.ps1 and add to your PowerShell profile
# Or run: powershell -File texteditor.ps1 [filename]

param(
    [Parameter(ValueFromRemainingArguments=$true)]
    [string[]]$FilePaths
)

$EditorPath = "c:\git\editer\dist\TextEditor.exe"

if ($FilePaths.Count -eq 0) {
    # No arguments - start editor without opening a file
    & $EditorPath
} else {
    # Arguments provided - open the specified file(s)
    foreach ($File in $FilePaths) {
        if (Test-Path $File) {
            $FullPath = (Get-Item $File).FullName
            & $EditorPath $FullPath
        } else {
            Write-Error "File not found: $File"
        }
    }
}
