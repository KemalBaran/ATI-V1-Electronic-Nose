$ErrorActionPreference = 'Stop'
$reportRoot = 'C:\Users\kemal\OneDrive\Masaüstü\müh_tasarımı'
$wordApp = $null
$wordDoc = $null
try {
 $wordApp = New-Object -ComObject Word.Application
 $wordApp.Visible = $false
 $wordApp.DisplayAlerts = 0
 $wordDoc = $wordApp.Documents.Open((Join-Path $reportRoot 'output\pdf\ATI_Guncelleme_ve_Veri_Seti_Raporu.docx'), $false, $true)
 $wordDoc.Repaginate()
 $wordDoc.ExportAsFixedFormat((Join-Path $reportRoot 'output\pdf\ATI_Guncelleme_ve_Veri_Seti_Raporu.pdf'), 17)
 Write-Output 'PDF oluşturuldu.'
} finally {
 if ($null -ne $wordDoc) { $wordDoc.Close(0) }
 if ($null -ne $wordApp) { $wordApp.Quit() }
}

