import Chat from "@/components/chat";

export const metadata = { title: "ជំនួយការស្វែងរកច្បាប់" };

export default async function ChatPage({ searchParams }: {
  searchParams: Promise<Record<string, string | string[] | undefined>>;
}) {
  const params = await searchParams;
  const value = params.q;
  const initialQuestion = typeof value === "string" ? value.trim().slice(0, 180) : "";
  return <section className="chat-screen"><Chat initialQuestion={initialQuestion} /></section>;
}
