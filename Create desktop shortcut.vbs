' Creates a HyperClean shortcut on your desktop.
Option Explicit
Dim shell, fso, base, desk, lnk, target
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
base = fso.GetParentFolderName(WScript.ScriptFullName)
desk = shell.SpecialFolders("Desktop")
If fso.FileExists(base & "\HyperClean.exe") Then
  target = base & "\HyperClean.exe"
Else
  target = base & "\HyperClean.vbs"
End If
Set lnk = shell.CreateShortcut(desk & "\HyperClean.lnk")
lnk.TargetPath = target
lnk.WorkingDirectory = base
lnk.IconLocation = base & "\app.ico"
lnk.Description = "HyperClean - boost memory, clean junk, remove unused apps"
lnk.Save
MsgBox "HyperClean shortcut created on your desktop.", 64, "HyperClean"
