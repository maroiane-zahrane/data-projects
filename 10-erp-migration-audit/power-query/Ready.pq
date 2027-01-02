// The products that can be loaded in the new ERP.
let
    NoError = Table.SelectRows(Audit, each List.IsEmpty([Broken rules])),
    Result = Table.RemoveColumns(NoError, {"Broken rules"})
in
    Result
