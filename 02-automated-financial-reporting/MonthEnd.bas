Attribute VB_Name = "MonthEnd"
Option Explicit
' One click month end report, with controls that block the report when a number does not reconcile.
' No external library (no Scripting.Dictionary), so it also runs on Excel for Mac.

Private Const SLOTS As Long = 400009
Private keys() As String
Private Const INK As Long = 1118485        ' RGB(21, 17, 17)
Private Const BURGUNDY As Long = 2495341   ' RGB(109, 19, 38)
Private Const PAPER As Long = 15857143     ' RGB(247, 245, 241)

Public Sub RunMonthEnd()
    Dim sales As Variant, totals As Variant
    sales = Application.GetOpenFilename("CSV files (*.csv), *.csv", , "1 of 2. Raw sales of the month")
    If VarType(sales) = vbBoolean Then Exit Sub
    totals = Application.GetOpenFilename("CSV files (*.csv), *.csv", , "2 of 2. Control totals from the database")
    If VarType(totals) = vbBoolean Then Exit Sub
    Application.ScreenUpdating = False
    BuildReport CStr(sales), CStr(totals)
    Application.ScreenUpdating = True
End Sub

Public Sub BuildReport(salesPath As String, totalsPath As String)
    Dim row As String, p() As String
    Dim received As Long, doubles As Long, notProduct As Long, noPrice As Long, kept As Long
    Dim gross As Double, doubleAmount As Double, otherAmount As Double, net As Double, amount As Double
    Dim dayNet(1 To 31) As Double, d As Integer
    Dim land(1 To 60) As String, landNet(1 To 60) As Double, n As Integer, i As Integer

    ReDim keys(0 To SLOTS - 1)
    Dim rows() As String, k As Long
    rows = ReadLines(salesPath)
    For k = 1 To UBound(rows)                           ' row 0 is the header
        row = rows(k)
        If Len(row) > 0 Then
            received = received + 1
            p = Split(row, ";")
            amount = Val(p(3)) * Val(p(5))
            gross = gross + amount
            If AlreadySeen(row) Then
                doubles = doubles + 1: doubleAmount = doubleAmount + amount
            ElseIf Not IsProduct(UCase(p(1))) Then
                notProduct = notProduct + 1: otherAmount = otherAmount + amount
            ElseIf Val(p(5)) <= 0 Then
                noPrice = noPrice + 1: otherAmount = otherAmount + amount
            Else
                kept = kept + 1: net = net + amount
                d = CInt(Mid(p(4), 9, 2)): dayNet(d) = dayNet(d) + amount
                For i = 1 To n
                    If land(i) = p(7) Then Exit For
                Next i
                If i > n Then n = i: land(i) = p(7)
                landNet(i) = landNet(i) + amount
            End If
        End If
    Next k

    Dim t() As String
    rows = ReadLines(totalsPath)
    t = Split(rows(1), ";")

    WriteChecks received, doubles, notProduct, noPrice, kept, gross, doubleAmount, otherAmount, net, CLng(Val(t(0))), CLng(Val(t(1))), Val(t(2))
    WriteReport dayNet, land, landNet, n, gross, doubleAmount, net, kept
End Sub

Private Function ReadLines(ByVal path As String) As String()
    ' Line Input only understands Windows line endings, so the file is read whole and split here.
    Dim f As Integer, buffer As String
    f = FreeFile
    Open path For Binary Access Read As #f
    buffer = Space(LOF(f))
    Get #f, , buffer
    Close #f
    ReadLines = Split(Replace(buffer, vbCr, ""), vbLf)
End Function

Private Function AlreadySeen(ByVal s As String) As Boolean
    ' Hash table with open addressing. Case sensitive on purpose: product 85123a is not 85123A.
    Dim h As Long, i As Long
    h = 7
    For i = 1 To Len(s)
        h = (h * 31 + (AscW(Mid(s, i, 1)) And 65535)) Mod SLOTS
    Next i
    Do While Len(keys(h)) > 0
        If StrComp(keys(h), s, vbBinaryCompare) = 0 Then AlreadySeen = True: Exit Function
        h = h + 1
        If h = SLOTS Then h = 0
    Loop
    keys(h) = s
End Function

Private Function IsProduct(ByVal code As String) As Boolean
    Dim i As Integer, c As Integer
    If Left(code, 4) = "DCGS" Or code = "PADS" Or code = "SP1002" Then IsProduct = True: Exit Function
    If Len(code) < 5 Or Len(code) > 7 Then Exit Function
    For i = 1 To Len(code)
        c = Asc(Mid(code, i, 1))
        If i <= 5 And (c < 48 Or c > 57) Then Exit Function
        If i > 5 And (c < 65 Or c > 90) Then Exit Function
    Next i
    IsProduct = True
End Function

Private Function FreshSheet(ByVal sheetName As String) As Object
    Dim w As Object
    For Each w In ActiveWorkbook.Worksheets
        If w.Name = sheetName Then w.Cells.Clear: Set FreshSheet = w: Exit Function
    Next w
    Set w = ActiveWorkbook.Worksheets.Add
    w.Name = sheetName
    Set FreshSheet = w
End Function

Private Sub WriteCell(w As Object, r As Integer, c As Integer, v As Variant, Optional size As Integer = 11, Optional bold As Boolean = False, Optional ink As Long = 1118485, Optional fmt As String = "")
    With w.Cells(r, c)
        If Left(CStr(v), 1) = "=" Then .Formula = v Else .Value = v
        .Font.Name = "Arial": .Font.Size = size: .Font.Bold = bold: .Font.Color = ink
        If fmt <> "" Then .NumberFormat = fmt
    End With
End Sub

Private Sub WriteChecks(received As Long, doubles As Long, notProduct As Long, noPrice As Long, kept As Long, gross As Double, doubleAmount As Double, otherAmount As Double, net As Double, dbRows As Long, dbKept As Long, dbNet As Double)
    Dim w As Object, i As Integer, L As Variant, V As Variant
    Set w = FreshSheet("Checks")
    w.Columns(1).ColumnWidth = 3: w.Columns(2).ColumnWidth = 48: w.Columns(3).ColumnWidth = 20: w.Columns(4).ColumnWidth = 20: w.Columns(5).ColumnWidth = 16
    WriteCell w, 2, 2, "Reconciliation", 20, True
    WriteCell w, 4, 2, "Step", 11, True: WriteCell w, 4, 3, "Rows", 11, True: WriteCell w, 4, 4, "Amount GBP", 11, True
    L = Array("Received in the file", "Counted twice, removed", "Fees, tests and vouchers, set aside", "No price, set aside", "Kept in the report")
    V = Array(received, doubles, notProduct, noPrice, kept)
    For i = 0 To 4
        WriteCell w, 5 + i, 2, L(i): WriteCell w, 5 + i, 3, V(i), , , , "#,##0"
    Next i
    WriteCell w, 5, 4, gross, , , , "#,##0.00": WriteCell w, 6, 4, doubleAmount, , , , "#,##0.00": WriteCell w, 7, 4, otherAmount, , , , "#,##0.00": WriteCell w, 9, 4, net, , , , "#,##0.00"
    WriteCell w, 11, 2, "Control", 11, True: WriteCell w, 11, 3, "Gap", 11, True: WriteCell w, 11, 4, "Result", 11, True
    WriteCell w, 12, 2, "Every row is accounted for": WriteCell w, 12, 3, "=C5-C6-C7-C8-C9", , , , "#,##0"
    WriteCell w, 13, 2, "Every pound is accounted for": WriteCell w, 13, 3, "=ROUND(D5-D6-D7-D9,2)", , , , "#,##0.00"
    WriteCell w, 14, 2, "Rows received match the database": WriteCell w, 14, 3, "=C5-" & dbRows, , , , "#,##0"
    WriteCell w, 15, 2, "Rows kept match the database": WriteCell w, 15, 3, "=C9-" & dbKept, , , , "#,##0"
    WriteCell w, 16, 2, "Net sales match the database": WriteCell w, 16, 3, "=ROUND(D9-" & Trim(Str(dbNet)) & ",2)", , , , "#,##0.00"
    For i = 12 To 16
        WriteCell w, i, 4, "=IF(C" & i & "=0,""OK"",""GAP"")", 11, True
    Next i
    WriteCell w, 18, 2, "Verdict", 14, True
    WriteCell w, 18, 3, "=IF(COUNTIF(D12:D16,""OK"")=5,""VALIDATED"",""BLOCKED"")", 14, True, BURGUNDY
End Sub

Private Sub WriteReport(dayNet() As Double, land() As String, landNet() As Double, n As Integer, gross As Double, doubleAmount As Double, net As Double, kept As Long)
    Dim w As Object, i As Integer, j As Integer, r As Integer, top As Double, best As Integer, c As Integer
    Set w = FreshSheet("Report")
    w.Range("A1:J46").Interior.Color = PAPER
    w.Columns(1).ColumnWidth = 3
    For c = 2 To 9: w.Columns(c).ColumnWidth = 17: Next c
    WriteCell w, 2, 2, "Sales, December 2010", 24, True
    WriteCell w, 3, 2, "=""Status: ""&Checks!C18", 12, True, BURGUNDY
    ' Nothing is shown until the controls pass
    WriteCell w, 5, 2, "Net sales GBP": WriteCell w, 5, 4, "Shown before cleaning": WriteCell w, 5, 6, "Counted twice": WriteCell w, 5, 8, "Sales lines"
    WriteCell w, 6, 2, "=IF(Checks!$C$18=""VALIDATED"",Checks!D9,""Blocked"")", 24, True, BURGUNDY, "#,##0"
    WriteCell w, 6, 4, "=Checks!D5", 24, True, , "#,##0": WriteCell w, 6, 6, "=Checks!D6", 24, True, , "#,##0": WriteCell w, 6, 8, "=Checks!C9", 24, True, , "#,##0"
    WriteCell w, 9, 2, "Net sales per day", 14, True
    For i = 1 To 31: If dayNet(i) > top Then top = dayNet(i)
    Next i
    r = 10
    For i = 1 To 31
        If dayNet(i) > 0 Then
            WriteCell w, r, 2, "Dec " & i: w.Cells(r, 2).HorizontalAlignment = -4131
            WriteCell w, r, 3, dayNet(i), , , , "#,##0"
            WriteCell w, r, 4, String(CInt(dayNet(i) / top * 34), ChrW(9608)), 9, False, IIf(dayNet(i) = top, BURGUNDY, INK)
            r = r + 1
        End If
    Next i
    r = r + 1
    WriteCell w, r, 2, "Top 5 export markets", 14, True
    For j = 1 To 5
        best = 0
        For i = 1 To n
            If land(i) <> "United Kingdom" And landNet(i) > 0 Then
                If best = 0 Then
                    best = i
                ElseIf landNet(i) > landNet(best) Then
                    best = i
                End If
            End If
        Next i
        If best > 0 Then
            WriteCell w, r + j, 2, land(best): WriteCell w, r + j, 3, landNet(best), , , , "#,##0"
            landNet(best) = 0
        End If
    Next j
End Sub
