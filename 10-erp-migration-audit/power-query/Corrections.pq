// One row per error, with what to correct and who does it.
let
    Blocked = Table.SelectRows(Audit, each not List.IsEmpty([Broken rules])),
    OnePerError = Table.ExpandListColumn(Blocked, "Broken rules"),
    Renamed = Table.RenameColumns(OnePerError, {{"Broken rules", "Rule"}}),
    Joined = Table.NestedJoin(Renamed, {"Rule"}, Rules, {"Rule"}, "Details", JoinKind.LeftOuter),
    Explained = Table.ExpandTableColumn(Joined, "Details", {"Check", "Who corrects it"}),
    Columns = Table.SelectColumns(Explained, {"Product code", "Name", "Rule", "Check", "Who corrects it"}),
    Sorted = Table.Sort(Columns, {{"Who corrects it", Order.Ascending}, {"Rule", Order.Ascending}, {"Product code", Order.Ascending}})
in
    Sorted
