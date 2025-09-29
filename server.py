Attribute
VB_Name = "Module2"
Public
Function
GetShamsiDate()
As
String
Dim
miladiDate
As
Date
Dim
y
As
Integer, m
As
Integer, d
As
Integer
Dim
shamsiYear
As
Integer, shamsiMonth
As
Integer, shamsiDay
As
Integer

miladiDate = Date
' ����� ���� �����

y = Year(miladiDate)
m = Month(miladiDate)
d = Day(miladiDate)

' ����� �� ����
If
m < 3
Or(m=3
And
d < 21) Then
shamsiYear = y - 622
Else
shamsiYear = y - 621
End
If

Select
Case
m
Case
1
If
d < 21
Then
shamsiMonth = 10
shamsiDay = d + 11
Else
shamsiMonth = 11
shamsiDay = d - 20
End
If
Case
2
If
d < 20
Then
shamsiMonth = 11
shamsiDay = d + 12
Else
shamsiMonth = 12
shamsiDay = d - 19
End
If
Case
3
If
d < 21
Then
shamsiMonth = 12
shamsiDay = d + 10
Else
shamsiMonth = 1
shamsiDay = d - 20
End
If
Case
4
If
d < 21
Then
shamsiMonth = 1
shamsiDay = d + 12
Else
shamsiMonth = 2
shamsiDay = d - 20
End
If
Case
5
If
d < 22
Then
shamsiMonth = 2
shamsiDay = d + 11
Else
shamsiMonth = 3
shamsiDay = d - 21
End
If
Case
6
If
d < 22
Then
shamsiMonth = 3
shamsiDay = d + 11
Else
shamsiMonth = 4
shamsiDay = d - 21
End
If
Case
7
If
d < 23
Then
shamsiMonth = 4
shamsiDay = d + 10
Else
shamsiMonth = 5
shamsiDay = d - 22
End
If
Case
8
If
d < 23
Then
shamsiMonth = 5
shamsiDay = d + 10
Else
shamsiMonth = 6
shamsiDay = d - 22
End
If
Case
9
If
d < 23
Then
shamsiMonth = 6
shamsiDay = d + 10
Else
shamsiMonth = 7
shamsiDay = d - 22
End
If
Case
10
If
d < 23
Then
shamsiMonth = 7
shamsiDay = d + 9
Else
shamsiMonth = 8
shamsiDay = d - 22
End
If
Case
11
If
d < 22
Then
shamsiMonth = 8
shamsiDay = d + 10
Else
shamsiMonth = 9
shamsiDay = d - 21
End
If
Case
12
If
d < 22
Then
shamsiMonth = 9
shamsiDay = d + 10
Else
shamsiMonth = 10
shamsiDay = d - 21
End
If
End
Select

' ���� ���� ����� ���� �� ���� ���/���/��� �� ����� LTR Mark
GetShamsiDate = ChrW( & H200E) & Format(shamsiYear, "0000") & "/" & _
Format(shamsiMonth, "00") & "/" & _
Format(shamsiDay, "00")
End
Function

Sub
InsertCurrentShamsiDate(control
As
IRibbonControl)
Selection.Text = GetShamsiDate()
End
Sub

Sub
InsertSignature1(control
As
IRibbonControl)
InsertSignatureImage
"C:\Officebaz\emza1.png"
End
Sub

Sub
InsertSignature2(control
As
IRibbonControl)
InsertSignatureImage
"C:\Officebaz\emza2.png"
End
Sub

Sub
InsertSignature3(control
As
IRibbonControl)
InsertSignatureImage
"C:\Officebaz\emza3.png"
End
Sub

Private
Sub
InsertSignatureImage(filePath
As
String)
On
Error
Resume
Next

' ����� ���� ����
If
Dir(filePath) = ""
Then
Dim
response
As
Integer
response = MsgBox("���� ���� �� ���� " & " ���� �����." & vbCrLf & _
"��� ����� �� ������ ����� ����Ͽ", _
vbQuestion + vbYesNo, "���")

If
response = vbYes
Then
' ��� ���� ���ѐ� �� ��� ����
CreateObject("WScript.Shell").Run
"https://officebaz.ir/ex/%D8%AA%D8%A8%D8%AF%DB%8C%D9%84-%D8%B9%D8%AF%D8%AF-%D8%A8%D9%87-%D8%AD%D8%B1%D9%88%D9%81-%D8%AF%D8%B1-%D8%A7%DA%A9%D8%B3%D9%84/"
End
If
Exit
Sub
End
If

' ��� ����� �� ���� Shape (�� InlineShape)
Dim
shp
As
Shape
Set
shp = Selection.InlineShapes.AddPicture(_
FileName := filePath, _
LinkToFile := False, _
SaveWithDocument := True).ConvertToShape

' ����� ���� text wrapping �� In Front of Text
With
shp
.WrapFormat.Type = wdWrapFront
End
With

If
Err.Number <> 0
Then
MsgBox
"��� �� ��� �����: " & Err.Description, vbCritical
End
If
End
Sub

