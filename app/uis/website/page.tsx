import type { Metadata } from "next";
import WebsiteHome from "../../../uis/website/WebsiteHome";
import DesignFoundations from "../../../uis/website/DesignFoundations";
import BackofficeNavigationPreview from "../../../uis/backoffice/BackofficeNavigationPreview";

export const metadata: Metadata = {
  title: "TrackFlow Logistics",
  description: "Warehouse management, last-mile delivery, and reverse logistics for e-commerce in the United States and Spain.",
};

export default async function WebsiteRoute({ searchParams }: { searchParams: Promise<{ preview?: string }> }) {
  const query = await searchParams;
  if (query.preview === "backoffice-navigation") return <BackofficeNavigationPreview />;
  return query.preview === "foundations" ? <DesignFoundations /> : <WebsiteHome />;
}
