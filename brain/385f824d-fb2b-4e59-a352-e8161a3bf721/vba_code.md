Option Explicit

' ==============================================================================
' 機能A：週次更新（履歴保存機能付き）
' 「管理画面」のデータを「履歴」に保存し、今週データを先週枠へ移します。
' ==============================================================================
Sub Update_Weekly()
    Dim wsDash As Worksheet, wsHist As Worksheet
    Dim lastRowDash As Long, lastRowHist As Long
    Dim i As Long
    Dim answer As VbMsgBoxResult
    Dim updateDate As Date
    
    ' シート名を日本語版に設定
    Set wsDash = ThisWorkbook.Sheets("管理画面")
    Set wsHist = ThisWorkbook.Sheets("履歴")
    
    lastRowDash = wsDash.Cells(wsDash.Rows.Count, "C").End(xlUp).Row
    
    If lastRowDash < 3 Then
        MsgBox "更新対象のデータがありません。", vbExclamation
        Exit Sub
    End If
    
    answer = MsgBox("【週次更新を実行しますか？】" & vbCrLf & vbCrLf & _
                    "1. 現在のデータを「履歴」シートに保存します。" & vbCrLf & _
                    "2. 「今週」のデータを「先週」にコピーします。" & vbCrLf & _
                    "※この操作は元に戻せません。", vbYesNo + vbQuestion, "実行確認")
                    
    If answer = vbNo Then Exit Sub
    
    Application.ScreenUpdating = False
    updateDate = Date ' 今日の日付
    
    ' ---------------------------------------------------
    ' 1. 「履歴」シートへデータを積み上げ（保存）
    ' ---------------------------------------------------
    For i = 3 To lastRowDash
        ' 生徒名(C列)がある場合のみ保存
        If wsDash.Cells(i, 3).Value <> "" Then
            lastRowHist = wsHist.Cells(wsHist.Rows.Count, "A").End(xlUp).Row + 1
            
            wsHist.Cells(lastRowHist, 1).Value = updateDate            ' A: 更新日
            wsHist.Cells(lastRowHist, 2).Value = wsDash.Cells(i, 1).Value ' B: 学年
            wsHist.Cells(lastRowHist, 3).Value = wsDash.Cells(i, 3).Value ' C: 生徒名
            wsHist.Cells(lastRowHist, 4).Value = wsDash.Cells(i, 5).Value ' D: 今週の修得数
        End If
    Next i
    
    ' ---------------------------------------------------
    ' 2. 「管理画面」の更新（今週→先週）
    ' ---------------------------------------------------
    With wsDash.Range("D3:D" & lastRowDash)
        .Value = wsDash.Range("E3:E" & lastRowDash).Value
    End With
    
    Application.ScreenUpdating = True
    
    MsgBox "更新が完了しました。" & vbCrLf & _
           "履歴が保存され、先週データが更新されました。" & vbCrLf & _
           "「データソース」シートに新しいデータを貼り付けてください。", vbInformation
End Sub

' ==============================================================================
' 機能B：生徒名簿同期（追加・削除）
' 「名簿マスタ」と「管理画面」を同期させます。
' ==============================================================================
Sub Sync_Student_Data()
    Dim wsDash As Worksheet, wsMaster As Worksheet
    Dim lastRowMaster As Long, lastRowDash As Long
    Dim i As Long
    Dim grade As String, studentName As String
    Dim foundRange As Range
    Dim insertRow As Long
    Dim addedCount As Long, deletedCount As Long
    Dim matchFound As Boolean
    Dim masterNames As Object
    
    ' シート名を日本語版に設定
    Set wsDash = ThisWorkbook.Sheets("管理画面")
    Set wsMaster = ThisWorkbook.Sheets("名簿マスタ")
    Set masterNames = CreateObject("Scripting.Dictionary")
    
    Application.ScreenUpdating = False
    
    ' ---------------------------------------------------
    ' 1. 新規追加 & マスタデータの記憶
    ' ---------------------------------------------------
    lastRowMaster = wsMaster.Cells(wsMaster.Rows.Count, "B").End(xlUp).Row
    addedCount = 0
    
    If lastRowMaster >= 2 Then
        For i = 2 To lastRowMaster
            grade = wsMaster.Cells(i, 1).Value
            studentName = wsMaster.Cells(i, 2).Value
            
            If studentName <> "" Then
                ' 削除判定用にリスト保持
                If Not masterNames.exists(studentName) Then
                    masterNames.Add studentName, grade
                End If
                
                ' 重複チェック
                Set foundRange = Nothing
                On Error Resume Next
                Set foundRange = wsDash.Columns("C").Find(What:=studentName, LookIn:=xlValues, LookAt:=xlWhole)
                On Error GoTo 0
                
                If foundRange Is Nothing Then
                    ' --- 追加処理 ---
                    insertRow = FindInsertPosition(wsDash, grade)
                    wsDash.Rows(insertRow).Insert Shift:=xlDown, CopyOrigin:=xlFormatFromLeftOrAbove
                    
                    ' 書式コピー（3行目以降に追加時）
                    If insertRow > 3 Then
                        wsDash.Rows(insertRow - 1).Copy
                        wsDash.Rows(insertRow).PasteSpecial Paste:=xlPasteFormats
                        wsDash.Rows(insertRow).PasteSpecial Paste:=xlPasteFormulas
                    End If
                    
                    ' データ入力
                    With wsDash
                        .Cells(insertRow, 1).Value = grade
                        .Cells(insertRow, 2).Value = ""          ' 担当助手は空欄
                        .Cells(insertRow, 3).Value = studentName
                        .Cells(insertRow, 4).Value = 0
                    End With
                    addedCount = addedCount + 1
                End If
            End If
        Next i
    End If
    
    ' ---------------------------------------------------
    ' 2. 削除処理
    ' ---------------------------------------------------
    lastRowDash = wsDash.Cells(wsDash.Rows.Count, "C").End(xlUp).Row
    deletedCount = 0
    
    If lastRowDash >= 3 Then
        For i = lastRowDash To 3 Step -1
            studentName = wsDash.Cells(i, 3).Value
            
            ' マスタに存在しない名前なら行削除
            If studentName <> "" And Not masterNames.exists(studentName) Then
                wsDash.Rows(i).Delete
                deletedCount = deletedCount + 1
            End If
        Next i
    End If
    
    Application.CutCopyMode = False
    Application.ScreenUpdating = True
    
    If addedCount = 0 And deletedCount = 0 Then
        MsgBox "名簿とデータの差異はありませんでした。", vbInformation
    Else
        MsgBox "同期完了：" & vbCrLf & _
               "・追加: " & addedCount & " 名" & vbCrLf & _
               "・削除: " & deletedCount & " 名", vbInformation
    End If

End Sub

' 挿入位置を特定するヘルパー関数
Function FindInsertPosition(ws As Worksheet, targetGrade As String) As Long
    Dim r As Long
    Dim lastRow As Long
    
    lastRow = ws.Cells(ws.Rows.Count, "C").End(xlUp).Row
    
    If lastRow < 3 Then
        FindInsertPosition = 3
        Exit Function
    End If
    
    For r = lastRow To 3 Step -1
        If ws.Cells(r, 1).Value = targetGrade Then
            FindInsertPosition = r + 1
            Exit Function
        End If
    Next r
    
    FindInsertPosition = lastRow + 1
End Function
