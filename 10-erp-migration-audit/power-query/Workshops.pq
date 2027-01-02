// The reference list. A workshop that is not in it does not exist for the ERP.
let
    Folder = "https://raw.githubusercontent.com/maroiane-zahrane/data-projects/main/10-erp-migration-audit/data/",
    Source = Csv.Document(Web.Contents(Folder & "workshops.csv"), [Delimiter = ",", Encoding = 65001]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true])
in
    Headers
