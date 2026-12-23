import { EmptyState } from "@/components/library";

export default function NotFound() {
  return (
    <>
      <a className="back" href="/">← សៀវភៅទាំងអស់</a>
      <EmptyState title="រកមិនឃើញទំព័រ" message="រកមិនឃើញសៀវភៅ ឬមាត្រានេះក្នុងបណ្ណាល័យទេ។" />
    </>
  );
}
