param(
    [Parameter(Mandatory)][string]$Stage2,
    [Parameter(Mandatory)][string]$Evidence,
    [Parameter(Mandatory)][string]$Maven,
    [Parameter(Mandatory)][string]$Jdk,
    [Parameter(Mandatory)][string]$Cache,
    [Parameter(Mandatory)][string]$JaCoCo,
    [ValidateSet('full','focused','probe')][string]$Mode = 'full',
    [string]$ProbeSelection,
    [string]$ProbeLabel
)
$ErrorActionPreference = 'Stop'
$Stage2 = (Resolve-Path -LiteralPath $Stage2).Path
$Evidence = (Resolve-Path -LiteralPath $Evidence).Path
$env:JAVA_HOME = (Resolve-Path -LiteralPath $Jdk).Path
$env:PATH = "$env:JAVA_HOME/bin;$env:PATH"
$env:MAVEN_OPTS = ''
Remove-Item Env:JDK_JAVA_OPTIONS, Env:JAVA_TOOL_OPTIONS, Env:LLM_API_KEY, Env:KUMA_API_KEY, Env:PHOTOPILOT_SHUTTER_SAMPLE -ErrorAction SilentlyContinue
$common = @('-B','-o',"-Dmaven.repo.local=$Cache",'-Pkuma-eval','-Dmaven.compiler.fork=true')
$sourcePom = Join-Path $Stage2 'pom.xml'
$coveragePom = Join-Path $Stage2 'phase-e-coverage-pom.xml'
$coverageTarget = Join-Path $Stage2 'target/coverage'
$coverageExec = Join-Path $coverageTarget 'coverage.exec'
$agent = Join-Path $JaCoCo 'agent.jar'
$fragment = "-javaagent:$agent=destfile=$coverageExec"
$contents = Get-Content -Raw $sourcePom
$buildOffset = $contents.IndexOf('<build>') + '<build>'.Length
$contents = $contents.Insert($buildOffset,'<directory>target/coverage</directory>')
$contents = $contents.Replace('--enable-native-access=ALL-UNNAMED</argLine>', ('--enable-native-access=ALL-UNNAMED &quot;' + [Security.SecurityElement]::Escape($fragment) + '&quot;</argLine>'))
Set-Content -LiteralPath $coveragePom -Value $contents -Encoding utf8
Push-Location $Stage2
try {
    function Invoke-Suite([string]$Label, [bool]$Instrumented, [string[]]$Goals, [string]$Selection) {
        $destination = New-Item -ItemType Directory -Path "$Evidence/JUnit/$Label"
        $selectedPom = if ($Instrumented) { $coveragePom } else { $sourcePom }
        $target = if ($Instrumented) { $coverageTarget } else { Join-Path $Stage2 'target' }
        $actualReports = Join-Path $target 'surefire-reports'
        if (Test-Path $actualReports) { throw "Pre-existing reports in $actualReports" }
        $arguments = $common + @('-f', $selectedPom)
        if ($Selection) { $arguments += "-Dtest=$Selection" }
        $arguments += $Goals
        $started = [DateTimeOffset]::UtcNow
        & $Maven @arguments *> "$destination/maven.log"
        $exitCode = $LASTEXITCODE
        [ordered]@{
            label = $Label
            instrumentation = $Instrumented
            arguments = $arguments
            start_utc = $started.ToString('o')
            finish_utc = [DateTimeOffset]::UtcNow.ToString('o')
            exit = $exitCode
        } | ConvertTo-Json | Set-Content -Encoding utf8 "$destination/receipt.json"
        if (Test-Path $actualReports) { Move-Item -LiteralPath $actualReports -Destination $destination }
        Write-Output "$Label exit=$exitCode"
    }

    if ($Mode -eq 'full') {
        & $Maven -version *> "$Evidence/Logs/maven-version.txt"
        & java -version *> "$Evidence/Logs/java-version.txt"
        Invoke-Suite 'full-uninstrumented' $false @('package') ''
        $snapshotNames = @('appearance-chooser-blue-light.png','appearance-home-blue-light.png',
            'appearance-inventory-sage-light-0.png','appearance-photo-preview-peach-dark-0.png','custom-hue-120-light.png')
        foreach ($name in $snapshotNames) {
            Get-ChildItem 'target' -Recurse -File -Filter $name |
                Select-Object -First 1 | Copy-Item -Destination "$Evidence/Screenshots"
        }
        Invoke-Suite 'full-instrumented' $true @('test') ''
        if (Test-Path $coverageExec) {
            Copy-Item $coveragePom "$Evidence/JaCoCo/instrumentation-pom.xml"
            Copy-Item $coverageExec "$Evidence/JaCoCo/full.exec"
            $reportArgs = @('report',"$Evidence/JaCoCo/full.exec",'--classfiles',"$coverageTarget/classes",
                '--sourcefiles','src/main/java','--sourcefiles','src/kuma/java','--html',"$Evidence/JaCoCo/html",
                '--xml',"$Evidence/JaCoCo/coverage.xml",'--csv',"$Evidence/JaCoCo/coverage.csv")
            & java -jar "$JaCoCo/cli.jar" @reportArgs *> "$Evidence/JaCoCo/report.log"
            if ($LASTEXITCODE) { throw 'JaCoCo report generation failed' }
        }
    } elseif ($Mode -eq 'focused') {
        $hue = 'AppearanceGuiTest#customHueAddsALivePastelThemeBesideThePresetsAndSavesWithoutAButton'
        for ($attempt = 1; $attempt -le 3; $attempt++) {
            Invoke-Suite "hue-plain-$attempt" $false @('test') $hue
            Invoke-Suite "hue-jacoco-$attempt" $true @('test') $hue
        }
        Invoke-Suite 'appearance-plain' $false @('test') 'AppearanceGuiTest,ThemeTest'
        Invoke-Suite 'appearance-jacoco' $true @('test') 'AppearanceGuiTest,ThemeTest'
    } else {
        if (!$ProbeSelection -or !$ProbeLabel) { throw 'A probe label and test selection are required' }
        Invoke-Suite $ProbeLabel $false @('test') $ProbeSelection
    }
} finally {
    Pop-Location
}
