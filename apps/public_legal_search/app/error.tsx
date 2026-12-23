"use client";

export default function ErrorPage({ reset }: { reset: () => void }) {
  return (
    <div className="empty">
      <strong>មិនអាចបើកទំព័រនេះបានទេ</strong>
      <p>សូមព្យាយាមម្ដងទៀត។</p>
      <button className="button secondary" onClick={reset}>ព្យាយាមម្ដងទៀត</button>
    </div>
  );
}
