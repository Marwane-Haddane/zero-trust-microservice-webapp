rule Python_Dynamic_Base64_Execution
{
    meta:
        description = "Review Python files combining dynamic execution and base64 decoding"
        purpose = "Heuristic for manual review; legitimate code can match"
    strings:
        $decode = "b64decode" ascii
        $exec = /\b(exec|eval)\s*\(/ ascii
    condition:
        filesize < 2MB and $decode and $exec
}
