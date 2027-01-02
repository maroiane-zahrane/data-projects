// Apply the ten rules to each product. The column "Broken rules" is an empty list when the product is ready.
let
    Metals = {"Yellow gold 750", "White gold 750", "Rose gold 750", "Platinum 950"},
    Steps = [Not started = 0, In progress = 1, Approved = 2],
    KnownWorkshops = List.Buffer(Workshops[Workshop]),
    Digits = {"0".."9"},

    IsEmpty = (value as nullable text) as logical => value = null or Text.Trim(value) = "",
    Step = (name as text) as number => Record.Field(Steps, name),
    IsCode = (code as text) as logical =>
        Text.Length(code) = 8 and Text.StartsWith(code, "JW-") and Text.Length(Text.Select(Text.End(code, 5), Digits)) = 5,

    // "1,25" and "0.8 ct" must be refused, not converted
    IsCarats = (value as text) as logical =>
        let
            OnlyDigits = Text.Select(value, Digits & {"."}) = value,
            AsNumber = if OnlyDigits then (try Number.FromText(value, "en-US") otherwise null) else null
        in
            AsNumber <> null and AsNumber >= 0.01 and AsNumber <= 50,

    BrokenRules = (p as record) as list =>
        List.RemoveNulls({
            if p[Copies] > 1 then "R01" else null,
            if not IsCode(p[Product code]) then "R02" else null,
            if IsEmpty(p[Metal]) then "R03" else null,
            if not IsEmpty(p[Metal]) and not List.Contains(Metals, p[Metal]) then "R04" else null,
            if p[Main stone] <> "None" and IsEmpty(p[Carats]) then "R05" else null,
            if not IsEmpty(p[Carats]) and not IsCarats(p[Carats]) then "R06" else null,
            if IsEmpty(p[Customs code]) then "R07" else null,
            if not IsEmpty(p[Customs code]) and p[Customs code] <> "711319" then "R08" else null,
            if not List.Contains(KnownWorkshops, p[Workshop]) then "R09" else null,
            if Step(p[Prototype]) > Step(p[Design]) or Step(p[Production]) > Step(p[Prototype]) then "R10" else null
        }),

    Counted = Table.Group(Products, {"Product code"}, {{"Copies", each Table.RowCount(_), Int64.Type}}),
    Joined = Table.NestedJoin(Products, {"Product code"}, Counted, {"Product code"}, "Count", JoinKind.LeftOuter),
    WithCopies = Table.ExpandTableColumn(Joined, "Count", {"Copies"}),
    Checked = Table.AddColumn(WithCopies, "Broken rules", each BrokenRules(_), type list),
    Result = Table.RemoveColumns(Checked, {"Copies"})
in
    Result
