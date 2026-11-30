$ErrorActionPreference = 'Stop'

$stocks = @(
    @{ Ticker = 'AAPL'; Company = 'Apple Inc.'; Sector = 'Technology' }
    @{ Ticker = 'MSFT'; Company = 'Microsoft Corporation'; Sector = 'Technology' }
    @{ Ticker = 'NVDA'; Company = 'NVIDIA Corporation'; Sector = 'Technology' }
    @{ Ticker = 'ORCL'; Company = 'Oracle Corporation'; Sector = 'Technology' }
    @{ Ticker = 'JNJ'; Company = 'Johnson & Johnson'; Sector = 'Healthcare' }
    @{ Ticker = 'PFE'; Company = 'Pfizer Inc.'; Sector = 'Healthcare' }
    @{ Ticker = 'UNH'; Company = 'UnitedHealth Group Incorporated'; Sector = 'Healthcare' }
    @{ Ticker = 'ABBV'; Company = 'AbbVie Inc.'; Sector = 'Healthcare' }
    @{ Ticker = 'JPM'; Company = 'JPMorgan Chase & Co.'; Sector = 'Financials' }
    @{ Ticker = 'BAC'; Company = 'Bank of America Corporation'; Sector = 'Financials' }
    @{ Ticker = 'GS'; Company = 'The Goldman Sachs Group, Inc.'; Sector = 'Financials' }
    @{ Ticker = 'V'; Company = 'Visa Inc.'; Sector = 'Financials' }
    @{ Ticker = 'KO'; Company = 'The Coca-Cola Company'; Sector = 'Consumer' }
    @{ Ticker = 'WMT'; Company = 'Walmart Inc.'; Sector = 'Consumer' }
    @{ Ticker = 'MCD'; Company = "McDonald's Corporation"; Sector = 'Consumer' }
    @{ Ticker = 'PG'; Company = 'The Procter & Gamble Company'; Sector = 'Consumer' }
    @{ Ticker = 'XOM'; Company = 'Exxon Mobil Corporation'; Sector = 'Energy' }
    @{ Ticker = 'CVX'; Company = 'Chevron Corporation'; Sector = 'Energy' }
    @{ Ticker = 'COP'; Company = 'ConocoPhillips'; Sector = 'Energy' }
    @{ Ticker = 'SLB'; Company = 'SLB'; Sector = 'Energy' }
)

$periodStart = [DateTimeOffset]::Parse('2025-01-01T00:00:00Z').ToUnixTimeSeconds()
$periodEnd = [DateTimeOffset]::Parse('2026-01-01T00:00:00Z').ToUnixTimeSeconds()
$outputDirectory = Join-Path $PSScriptRoot '..\data'
$outputPath = Join-Path $outputDirectory 'stocks.csv'

New-Item -ItemType Directory -Force -Path $outputDirectory | Out-Null
$rows = [System.Collections.Generic.List[object]]::new()

foreach ($stock in $stocks) {
    $url = "https://query1.finance.yahoo.com/v8/finance/chart/$($stock.Ticker)?period1=$periodStart&period2=$periodEnd&interval=1d&events=history&includeAdjustedClose=true"
    $response = Invoke-RestMethod -Uri $url -Headers @{ 'User-Agent' = 'Smart-Money educational project' }
    $result = $response.chart.result[0]
    if ($null -eq $result) {
        throw "Yahoo Finance returned no result for $($stock.Ticker)."
    }

    $timestamps = @($result.timestamp)
    $adjustedCloses = @($result.indicators.adjclose[0].adjclose)
    for ($index = 0; $index -lt $timestamps.Count; $index++) {
        $adjustedClose = $adjustedCloses[$index]
        if ($null -ne $adjustedClose) {
            $tradingDate = [DateTimeOffset]::FromUnixTimeSeconds([int64]$timestamps[$index]).UtcDateTime.ToString('yyyy-MM-dd')
            $rows.Add([pscustomobject]@{
                ticker = $stock.Ticker
                company_name = $stock.Company
                sector = $stock.Sector
                date = $tradingDate
                adjusted_close = ([decimal]$adjustedClose).ToString('0.##########', [Globalization.CultureInfo]::InvariantCulture)
            })
        }
    }
}

$rows | Sort-Object ticker, date | Export-Csv -Path $outputPath -NoTypeInformation -Encoding utf8
Write-Host "Wrote $($rows.Count) rows for $($stocks.Count) stocks to $outputPath"
