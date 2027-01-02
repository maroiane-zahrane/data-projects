// The ten rules, with the team that corrects each of them.
let
    Folder = "https://raw.githubusercontent.com/maroiane-zahrane/data-projects/main/10-erp-migration-audit/",
    Source = Csv.Document(Web.Contents(Folder & "rules.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true])
in
    Headers
