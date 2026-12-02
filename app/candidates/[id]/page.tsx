import CandidateDetailClient from "./CandidateDetailClient";

interface CandidateDetailPageProps {
  params: Promise<{ id: string }>;
}

export default async function CandidateDetailPage({ params }: CandidateDetailPageProps) {
  return <CandidateDetailClient id={(await params).id} />;
}
