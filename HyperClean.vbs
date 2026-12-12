' HyperClean launcher — starts the local service without a console window.
Option Explicit
Dim shell, fso, base, script
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
base = fso.GetParentFolderName(WScript.ScriptFullName)
script = base & "\app.py"
shell.CurrentDirectory = base
On Error Resume Next
shell.Run "pythonw.exe """ & script & """", 0, False
If Err.Number <> 0 Then
  Err.Clear
  shell.Run "python.exe """ & script & """", 0, False
End If
On Error Goto 0
