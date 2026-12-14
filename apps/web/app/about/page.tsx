export default function AboutPage() {
  return (
    <div className="max-w-2xl space-y-6">
      <h1 className="text-2xl font-bold">About BetWise AI</h1>
      <div className="card space-y-4 text-gray-300 text-sm leading-relaxed">
        <p>
          BetWise AI is an informational football analytics platform. We analyse historical match
          results, team form, and statistical patterns to estimate outcome probabilities.
        </p>
        <p>
          <strong className="text-white">We do not offer betting, gambling, deposits, or guaranteed tips.</strong>
          All predictions include model version, supporting statistics, and confidence notes so you
          can judge the evidence yourself.
        </p>
        <p>
          Languages planned: English, Amharic (አማርኛ), and Afaan Oromo. The platform is designed
          with Ethiopian and international audiences in mind.
        </p>
        <p className="text-gray-500">
          Data sources for this MVP include football-data.co.uk historical results. Ethiopian league
          coverage requires a commercial data provider and is not yet included.
        </p>
      </div>
    </div>
  );
}
