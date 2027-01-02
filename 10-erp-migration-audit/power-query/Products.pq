// The product file exported from the old system. Every column is read as text, so that "1,25" stays visible.
let
    Folder = "https://raw.githubusercontent.com/maroiane-zahrane/data-projects/main/10-erp-migration-audit/data/",
    Source = Csv.Document(Web.Contents(Folder & "products.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    AsText = Table.TransformColumnTypes(Headers, List.Transform(Table.ColumnNames(Headers), each {_, type text}))
in
    AsText
