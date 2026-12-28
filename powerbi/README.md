# Power BI report

A Power BI project with two pages: a live overview, and enrollment with AI use. It holds no data. It reads the
public files in this repository, so every refresh loads the newest figures.

## Open it

1. Download this repository (green **Code** button, then **Download ZIP**) and unzip it.
2. Open `HigherEdOutlook.pbip` in Power BI Desktop (free, Windows).
3. If asked how to sign in to `raw.githubusercontent.com`, choose **Anonymous**. If asked about privacy, choose **Public**.
4. Select **Refresh**.

## Put it online with automatic updates

1. In Desktop, select **Publish** and choose **My workspace**.
2. At [app.powerbi.com](https://app.powerbi.com), open the semantic model's settings. Set the credentials to **Anonymous**, then turn on
   **Scheduled refresh**, once a day.
3. Open the report and select **File > Embed report > Publish to web (public)**. Copy the link.

Publish to web needs a Power BI licence, and an administrator of your Power BI organization must allow it
([Microsoft's guide](https://learn.microsoft.com/power-bi/collaborate-share/service-publish-to-web)). Anyone with the link can see the
report, which is fine here because all the data is public.

## Checked

The files pass Microsoft's report validator and published file schemas. They were written without Power BI Desktop, so the first
opening is also the first full test.
