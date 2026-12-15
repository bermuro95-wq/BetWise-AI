
import { readFile } from "fs/promises";
import { join } from "path";

type ClassMetrics = {
  precision: number;
  recall: number;
  f1: number;
  support: number;
};

type ClassificationMetrics = {
  algorithm: string;
  rows: number;
  classes: string[];
  accuracy: number;
  log_loss: number;
  brier: number;
  macro_precision: number;
  macro_recall: number;
  macro_f1: number;
  weighted_precision: number;
  weighted_recall: number;
  weighted_f1: number;
  confusion_matrix: number[][];
  per_class: Record<string, ClassMetrics>;
};

type RegressionMetrics = {
  algorithm: string;
  rows: number;
  mae: number;
  rmse: number;
  mean_actual: number;
  mean_predicted: number;
  mean_error: number;
  within_1_goal: number;
  within_2_goals: number;
};

type EvaluationReport = {
  model_version: string;
  evaluation_type: string;
  test_period: {
    start: string;
    end: string;
  };
  test_rows: number;
  feature_count: number;
  competitions: string[];
  competition_count: number;
  classification: {
    "1x2": ClassificationMetrics;
    over_25: ClassificationMetrics;
    btts: ClassificationMetrics;
  };
  regression: {
    home_goals: RegressionMetrics;
    away_goals: RegressionMetrics;
  };
  limitations: string[];
};

type CalibrationRow = {
  task: string;
  class: string;
  bin: number;
  lower_probability: number;
  upper_probability: number;
  mean_predicted_probability: number;
  observed_frequency: number;
  samples: number;
};

type CompetitionRow = {
  competition: string;
  task: string;
  algorithm: string;
  matches: number;
  accuracy: number | null;
  log_loss: number | null;
  mae: number | null;
  rmse: number | null;
};

type CompetitionSummary = {
  competition: string;
  matches: number;
  oneXTwoAccuracy: number | null;
  overAccuracy: number | null;
  bttsAccuracy: number | null;
  homeMae: number | null;
  awayMae: number | null;
};

function percent(value: number) {
  return `${(value * 100).toFixed(2)}%`;
}

function decimal(value: number) {
  return value.toFixed(3);
}

function MetricCard({
  label,
  value,
  description,
  warning = false,
}: {
  label: string;
  value: string;
  description: string;
  warning?: boolean;
}) {
  return (
    <div className="card min-w-0 overflow-hidden">
      <p className="text-sm text-gray-400 break-words">{label}</p>
      <p
        className={`mt-2 text-xl sm:text-2xl font-bold break-words tabular-nums ${
          warning ? "text-amber-400" : "text-white"
        }`}
      >
        {value}
      </p>
      <p className="mt-2 text-xs text-gray-500 break-words">
        {description}
      </p>
    </div>
  );
}

function ProgressBar({
  label,
  value,
}: {
  label: string;
  value: number;
}) {
  const width = Math.max(0, Math.min(value * 100, 100));

  return (
    <div className="min-w-0 space-y-2">
      <div className="flex flex-wrap justify-between gap-2 text-sm">
        <span className="text-gray-300 break-words">{label}</span>
        <span className="text-gray-400 tabular-nums shrink-0">
          {percent(value)}
        </span>
      </div>

      <div className="h-2 rounded-full bg-gray-800 overflow-hidden">
        <div
          className="h-full rounded-full bg-brand-500"
          style={{ width: `${width}%` }}
        />
      </div>
    </div>
  );
}

function SectionTitle({
  title,
  description,
}: {
  title: string;
  description: string;
}) {
  return (
    <div className="mb-5 min-w-0">
      <h2 className="text-xl font-bold text-white break-words">
        {title}
      </h2>
      <p className="mt-1 text-sm text-gray-400 break-words">
        {description}
      </p>
    </div>
  );
}

function ConfusionMatrix({
  matrix,
  labels,
}: {
  matrix: number[][];
  labels: string[];
}) {
  return (
    <div className="w-full min-w-0">
      <div className="w-full min-w-0 overflow-x-auto">
        <table className="w-full min-w-[420px] text-sm text-center">
          <thead>
            <tr>
              <th className="p-3 text-gray-500 text-left">
                Actual / Predicted
              </th>
              {labels.map((label) => (
                <th key={label} className="p-3 text-gray-300">
                  {label}
                </th>
              ))}
            </tr>
          </thead>

          <tbody>
            {matrix.map((row, rowIndex) => (
              <tr key={rowIndex} className="border-t border-gray-800">
                <th className="p-3 text-left text-gray-300">
                  {labels[rowIndex]}
                </th>

                {row.map((value, columnIndex) => (
                  <td
                    key={columnIndex}
                    className={`p-3 font-semibold ${
                      rowIndex === columnIndex
                        ? "bg-emerald-500/10 text-emerald-400"
                        : "text-gray-400"
                    }`}
                  >
                    {value.toLocaleString()}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <p className="mt-3 text-xs text-gray-500">
        Rows represent actual classes. Columns represent predicted classes.
      </p>
    </div>
  );
}

function ClassificationSection({
  title,
  description,
  metrics,
  classLabels,
}: {
  title: string;
  description: string;
  metrics: ClassificationMetrics;
  classLabels: Record<string, string>;
}) {
  return (
    <section className="card min-w-0 space-y-6 overflow-hidden">
      <div className="flex min-w-0 flex-wrap items-start justify-between gap-3">
        <div className="min-w-0">
          <h3 className="text-lg font-bold break-words">{title}</h3>
          <p className="mt-1 text-sm text-gray-400 break-words">
            {description}
          </p>
        </div>

        <span className="badge max-w-full break-words bg-blue-500/10 text-blue-400">
          {metrics.algorithm.replaceAll("_", " ")}
        </span>
      </div>

      <div className="grid min-w-0 grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricCard
          label="Accuracy"
          value={percent(metrics.accuracy)}
          description="Correct predictions"
        />
        <MetricCard
          label="Log Loss"
          value={decimal(metrics.log_loss)}
          description="Lower is better"
        />
        <MetricCard
          label="Brier Score"
          value={decimal(metrics.brier)}
          description="Lower is better"
        />
        <MetricCard
          label="Macro F1"
          value={percent(metrics.macro_f1)}
          description="Average across classes"
        />
      </div>

      <div className="min-w-0">
        <h4 className="mb-4 text-sm font-semibold">
          Performance by class
        </h4>

        <div className="w-full min-w-0 overflow-x-auto">
          <table className="w-full min-w-[560px] text-sm text-left">
            <thead className="border-b border-gray-800 text-gray-500">
              <tr>
                <th className="py-3 pr-3">Class</th>
                <th className="px-3 py-3">Precision</th>
                <th className="px-3 py-3">Recall</th>
                <th className="px-3 py-3">F1</th>
                <th className="py-3 pl-3">Samples</th>
              </tr>
            </thead>

            <tbody>
              {metrics.classes.map((key) => {
                const item = metrics.per_class[key];

                return (
                  <tr
                    key={key}
                    className="border-b border-gray-800/70"
                  >
                    <td className="py-3 pr-3 font-medium">
                      {classLabels[key] || key}
                    </td>
                    <td className="px-3 py-3 tabular-nums">
                      {percent(item.precision)}
                    </td>
                    <td
                      className={`px-3 py-3 tabular-nums ${
                        title === "Match Result (1X2)" && key === "D"
                          ? "font-bold text-amber-400"
                          : ""
                      }`}
                    >
                      {percent(item.recall)}
                    </td>
                    <td className="px-3 py-3 tabular-nums">
                      {percent(item.f1)}
                    </td>
                    <td className="py-3 pl-3 tabular-nums">
                      {item.support.toLocaleString()}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      <div className="min-w-0">
        <h4 className="mb-3 text-sm font-semibold">
          Confusion matrix
        </h4>
        <ConfusionMatrix
          matrix={metrics.confusion_matrix}
          labels={metrics.classes.map(
            (key) => classLabels[key] || key
          )}
        />
      </div>

      <div className="grid min-w-0 grid-cols-1 sm:grid-cols-3 gap-4">
        <ProgressBar
          label="Macro precision"
          value={metrics.macro_precision}
        />
        <ProgressBar
          label="Macro recall"
          value={metrics.macro_recall}
        />
        <ProgressBar
          label="Macro F1"
          value={metrics.macro_f1}
        />
      </div>
    </section>
  );
}

function RegressionSection({
  title,
  metrics,
}: {
  title: string;
  metrics: RegressionMetrics;
}) {
  return (
    <section className="card min-w-0 space-y-5 overflow-hidden">
      <div className="flex min-w-0 flex-wrap items-center justify-between gap-3">
        <h3 className="text-lg font-bold break-words">{title}</h3>
        <span className="badge max-w-full break-words bg-purple-500/10 text-purple-400">
          {metrics.algorithm.replaceAll("_", " ")}
        </span>
      </div>

      <div className="grid min-w-0 grid-cols-1 sm:grid-cols-2 gap-3">
        <MetricCard
          label="MAE"
          value={decimal(metrics.mae)}
          description="Mean absolute error"
        />
        <MetricCard
          label="RMSE"
          value={decimal(metrics.rmse)}
          description="Root mean squared error"
        />
        <MetricCard
          label="Mean actual"
          value={decimal(metrics.mean_actual)}
          description="Average actual goals"
        />
        <MetricCard
          label="Mean predicted"
          value={decimal(metrics.mean_predicted)}
          description="Average predicted goals"
        />
      </div>

      <div className="min-w-0">
        <h4 className="mb-3 text-sm font-semibold">
          Prediction tolerance
        </h4>
        <div className="space-y-4">
          <ProgressBar
            label="Within 1 goal"
            value={metrics.within_1_goal}
          />
          <ProgressBar
            label="Within 2 goals"
            value={metrics.within_2_goals}
          />
        </div>
      </div>

      <p className="text-sm text-gray-400 break-words">
        Mean prediction error:{" "}
        <span className="font-semibold text-white">
          {metrics.mean_error > 0 ? "+" : ""}
          {decimal(metrics.mean_error)}
        </span>
      </p>
    </section>
  );
}

/* CSV loading and parsing */

function parseCsv(content: string): Record<string, string>[] {
  const lines = content.trim().split(/\r?\n/);

  if (lines.length < 2) {
    return [];
  }

  const headers = lines[0].split(",").map((header) => header.trim());

  return lines.slice(1).filter(Boolean).map((line) => {
    const values = line.split(",");

    return Object.fromEntries(
      headers.map((header, index) => [
        header,
        (values[index] ?? "").trim(),
      ])
    );
  });
}

function csvNumber(value: string | undefined): number | null {
  if (!value || value.toLowerCase() === "nan") {
    return null;
  }

  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : null;
}

async function loadPublicFile(filename: string) {
  const filePath = join(process.cwd(), "public", filename);
  return readFile(filePath, "utf8");
}

async function loadReport(): Promise<EvaluationReport> {
  const content = await loadPublicFile("evaluation_report.json");
  return JSON.parse(content) as EvaluationReport;
}

async function loadCalibration(): Promise<CalibrationRow[]> {
  const content = await loadPublicFile("calibration_metrics.csv");

  return parseCsv(content).map((row) => ({
    task: row.task,
    class: row.class,
    bin: Number(row.bin),
    lower_probability: Number(row.lower_probability),
    upper_probability: Number(row.upper_probability),
    mean_predicted_probability: Number(
      row.mean_predicted_probability
    ),
    observed_frequency: Number(row.observed_frequency),
    samples: Number(row.samples),
  }));
}

async function loadCompetitionMetrics(): Promise<CompetitionRow[]> {
  const content = await loadPublicFile("competition_metrics.csv");

  return parseCsv(content).map((row) => ({
    competition: row.competition,
    task: row.task,
    algorithm: row.algorithm,
    matches: Number(row.matches),
    accuracy: csvNumber(row.accuracy),
    log_loss: csvNumber(row.log_loss),
    mae: csvNumber(row.mae),
    rmse: csvNumber(row.rmse),
  }));
}

function buildCompetitionSummaries(
  rows: CompetitionRow[],
  competitionNames: string[]
): CompetitionSummary[] {
  return competitionNames.map((competition) => {
    const items = rows.filter(
      (row) => row.competition === competition
    );

    const getValue = (
      task: string,
      field: "accuracy" | "mae"
    ): number | null => {
      const item = items.find((row) => row.task === task);
      return item ? item[field] : null;
    };

    return {
      competition,
      matches: items[0]?.matches ?? 0,
      oneXTwoAccuracy: getValue("1x2", "accuracy"),
      overAccuracy: getValue("over_25", "accuracy"),
      bttsAccuracy: getValue("btts", "accuracy"),
      homeMae: getValue("home_goals", "mae"),
      awayMae: getValue("away_goals", "mae"),
    };
  });
}

/* Calibration dashboard */

function CalibrationSection({
  title,
  description,
  rows,
  classLabel,
}: {
  title: string;
  description: string;
  rows: CalibrationRow[];
  classLabel: string;
}) {
  const sortedRows = [...rows].sort((a, b) => a.bin - b.bin);

  if (sortedRows.length === 0) {
    return null;
  }

  return (
    <section className="card min-w-0 space-y-5 overflow-hidden">
      <div className="min-w-0">
        <h3 className="text-lg font-bold break-words">{title}</h3>
        <p className="mt-1 text-sm text-gray-400 break-words">
          {description}
        </p>
      </div>

      <div className="flex flex-wrap gap-4 text-xs text-gray-400">
        <span className="flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-sm bg-brand-500" />
          Predicted probability
        </span>
        <span className="flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-sm bg-emerald-400" />
          Observed frequency
        </span>
      </div>

      <div className="min-w-0 space-y-5">
        {sortedRows.map((row) => (
          <div
            key={`${row.task}-${row.class}-${row.bin}`}
            className="border-b border-gray-800/70 pb-4 last:border-0"
          >
            <div className="mb-3 flex flex-wrap justify-between gap-2">
              <div className="min-w-0">
                <p className="text-sm font-medium text-gray-200 break-words">
                  {classLabel} · Bin {row.bin}
                </p>
                <p className="mt-1 text-xs text-gray-500 break-words">
                  Probability range: {percent(row.lower_probability)}–
                  {percent(row.upper_probability)}
                </p>
              </div>

              <span className="shrink-0 text-xs text-gray-400">
                {row.samples.toLocaleString()} samples
              </span>
            </div>

            <div className="grid min-w-0 grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="min-w-0 space-y-1">
                <div className="flex justify-between gap-2 text-xs">
                  <span className="text-gray-400">Predicted</span>
                  <span className="text-gray-200">
                    {percent(row.mean_predicted_probability)}
                  </span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-gray-800">
                  <div
                    className="h-full rounded-full bg-brand-500"
                    style={{
                      width: `${Math.min(
                        100,
                        row.mean_predicted_probability * 100
                      )}%`,
                    }}
                  />
                </div>
              </div>

              <div className="min-w-0 space-y-1">
                <div className="flex justify-between gap-2 text-xs">
                  <span className="text-gray-400">Observed</span>
                  <span className="text-gray-200">
                    {percent(row.observed_frequency)}
                  </span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-gray-800">
                  <div
                    className="h-full rounded-full bg-emerald-400"
                    style={{
                      width: `${Math.min(
                        100,
                        row.observed_frequency * 100
                      )}%`,
                    }}
                  />
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>

      <p className="text-xs text-gray-500">
        Calibration compares predicted probabilities with observed
        outcome frequencies. Small bins may be unstable.
      </p>
    </section>
  );
}

function CalibrationDashboard({
  rows,
}: {
  rows: CalibrationRow[];
}) {
  const oneXTwoAway = rows.filter(
    (row) => row.task === "1x2" && row.class === "A"
  );

  const oneXTwoDraw = rows.filter(
    (row) => row.task === "1x2" && row.class === "D"
  );

  const oneXTwoHome = rows.filter(
    (row) => row.task === "1x2" && row.class === "H"
  );

  const overRows = rows.filter(
    (row) => row.task === "over_25" && row.class === "1"
  );

  const bttsRows = rows.filter(
    (row) => row.task === "btts" && row.class === "1"
  );

  return (
    <section className="min-w-0 space-y-5">
      <SectionTitle
        title="Probability calibration"
        description="Compare model confidence with the observed frequency of outcomes in the historical test dataset."
      />

      <div className="grid min-w-0 grid-cols-1 lg:grid-cols-2 gap-4">
        <CalibrationSection
          title="1X2 · Away win"
          description="Away-win probability reliability."
          rows={oneXTwoAway}
          classLabel="Away win"
        />

        <CalibrationSection
          title="1X2 · Draw"
          description="Draw probability reliability."
          rows={oneXTwoDraw}
          classLabel="Draw"
        />

        <CalibrationSection
          title="1X2 · Home win"
          description="Home-win probability reliability."
          rows={oneXTwoHome}
          classLabel="Home win"
        />

        <CalibrationSection
          title="Over 2.5 goals"
          description="Calibration for the Over 2.5 outcome."
          rows={overRows}
          classLabel="Over 2.5"
        />

        <CalibrationSection
          title="Both Teams To Score"
          description="Calibration for the BTTS Yes outcome."
          rows={bttsRows}
          classLabel="BTTS Yes"
        />
      </div>
    </section>
  );
}

/* Competition dashboard */

function CompetitionDashboard({
  rows,
  competitionNames,
}: {
  rows: CompetitionRow[];
  competitionNames: string[];
}) {
  const summaries = buildCompetitionSummaries(
    rows,
    competitionNames
  );

  return (
    <section className="card min-w-0 space-y-5 overflow-hidden">
      <SectionTitle
        title="Competition performance"
        description="Compare historical model performance across the six evaluated football competitions."
      />

      <div className="w-full min-w-0 overflow-x-auto">
        <table className="w-full min-w-[780px] text-sm text-left">
          <thead>
            <tr className="border-b border-gray-800 text-gray-400">
              <th className="py-3 pr-4">Competition</th>
              <th className="px-3 py-3">Matches</th>
              <th className="px-3 py-3">1X2 accuracy</th>
              <th className="px-3 py-3">Over 2.5 accuracy</th>
              <th className="px-3 py-3">BTTS accuracy</th>
              <th className="px-3 py-3">Home MAE</th>
              <th className="py-3 pl-3">Away MAE</th>
            </tr>
          </thead>

          <tbody>
            {summaries.map((item) => (
              <tr
                key={item.competition}
                className="border-b border-gray-800/70"
              >
                <td className="py-4 pr-4 font-medium text-white">
                  {item.competition}
                </td>
                <td className="px-3 py-4 tabular-nums text-gray-300">
                  {item.matches.toLocaleString()}
                </td>
                <td className="px-3 py-4 tabular-nums">
                  {item.oneXTwoAccuracy === null
                    ? "—"
                    : percent(item.oneXTwoAccuracy)}
                </td>
                <td className="px-3 py-4 tabular-nums">
                  {item.overAccuracy === null
                    ? "—"
                    : percent(item.overAccuracy)}
                </td>
                <td className="px-3 py-4 tabular-nums">
                  {item.bttsAccuracy === null
                    ? "—"
                    : percent(item.bttsAccuracy)}
                </td>
                <td className="px-3 py-4 tabular-nums">
                  {item.homeMae === null
                    ? "—"
                    : decimal(item.homeMae)}
                </td>
                <td className="py-4 pl-3 tabular-nums">
                  {item.awayMae === null
                    ? "—"
                    : decimal(item.awayMae)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="grid min-w-0 grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="min-w-0 rounded-lg bg-gray-800/50 p-4">
          <h3 className="text-sm font-semibold">
            Classification metrics
          </h3>
          <p className="mt-2 text-xs text-gray-400">
            Accuracy is the proportion of correctly classified
            matches. Higher values indicate more correct
            classifications in the evaluated sample.
          </p>
        </div>

        <div className="min-w-0 rounded-lg bg-gray-800/50 p-4">
          <h3 className="text-sm font-semibold">
            Goal prediction metrics
          </h3>
          <p className="mt-2 text-xs text-gray-400">
            MAE is the mean absolute goal prediction error.
            Lower values indicate smaller average errors.
          </p>
        </div>
      </div>

      <p className="text-xs text-gray-500">
        Each competition has its own historical test sample.
        Results are descriptive and do not guarantee future
        performance.
      </p>
    </section>
  );
}

/* Main page */

export default async function PerformancePage() {
  let report: EvaluationReport;
  let calibration: CalibrationRow[];
  let competitionRows: CompetitionRow[];

  try {
    [report, calibration, competitionRows] = await Promise.all([
      loadReport(),
      loadCalibration(),
      loadCompetitionMetrics(),
    ]);
  } catch {
    return (
      <div className="card min-w-0">
        <h1 className="text-2xl font-bold">
          Model Performance
        </h1>
        <p className="mt-3 break-words text-red-400">
          Evaluation data could not be loaded. Check that these
          files exist in apps/web/public:
          evaluation_report.json, calibration_metrics.csv,
          and competition_metrics.csv.
        </p>
      </div>
    );
  }

  const oneXTwo = report.classification["1x2"];
  const drawMetrics = oneXTwo.per_class["D"];

  return (
    <div className="min-w-0 space-y-8 overflow-hidden pb-10">
      <section className="min-w-0 space-y-3">
        <div className="flex flex-wrap items-center gap-2">
          <span className="badge bg-blue-500/10 text-blue-400">
            Historical evaluation
          </span>
          <span className="badge max-w-full break-words bg-gray-700 text-gray-300">
            {report.model_version}
          </span>
        </div>

        <h1 className="text-2xl font-bold sm:text-3xl lg:text-4xl break-words">
          Model Performance
        </h1>

        <p className="max-w-3xl break-words text-gray-400">
          Explore how BetWise AI performed on historical,
          previously unseen football matches. Metrics are
          calculated from the evaluation dataset, not live
          predictions.
        </p>
      </section>

      <section className="grid min-w-0 grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        <MetricCard
          label="Test matches"
          value={report.test_rows.toLocaleString()}
          description="Historical unseen matches"
        />
        <MetricCard
          label="Features"
          value={String(report.feature_count)}
          description="Model input features"
        />
        <MetricCard
          label="Competitions"
          value={String(report.competition_count)}
          description="Included in evaluation"
        />
        <MetricCard
          label="Test period"
          value={`${report.test_period.start.slice(0, 4)}–${report.test_period.end.slice(0, 4)}`}
          description={`${report.test_period.start} to ${report.test_period.end}`}
        />
      </section>

      <section className="card min-w-0 overflow-hidden border border-amber-500/30 bg-amber-500/5">
        <div className="flex min-w-0 flex-wrap justify-between gap-4">
          <div className="min-w-0 flex-1">
            <p className="text-sm font-semibold text-amber-400">
              Important model limitation
            </p>
            <h2 className="mt-2 text-lg font-bold break-words sm:text-xl">
              1X2 draw recall: {percent(drawMetrics.recall)}
            </h2>
            <p className="mt-2 max-w-2xl break-words text-sm text-gray-300">
              The model correctly identified only a small
              proportion of actual draws in the test dataset.
              This is a significant weakness in match-result
              predictions.
            </p>
          </div>

          <div className="shrink-0 text-3xl font-bold text-amber-400 sm:text-4xl">
            {percent(drawMetrics.recall)}
          </div>
        </div>
      </section>

      <section className="min-w-0 space-y-5">
        <SectionTitle
          title="Classification performance"
          description="Evaluation metrics for match outcomes and goal-related markets."
        />

        <ClassificationSection
          title="Match Result (1X2)"
          description="Away win, draw, or home win classification."
          metrics={oneXTwo}
          classLabels={{
            A: "Away win",
            D: "Draw",
            H: "Home win",
          }}
        />

        <ClassificationSection
          title="Over / Under 2.5 Goals"
          description="Prediction of whether a match has over or under 2.5 total goals."
          metrics={report.classification.over_25}
          classLabels={{
            "0": "Under 2.5",
            "1": "Over 2.5",
          }}
        />

        <ClassificationSection
          title="Both Teams To Score"
          description="Prediction of whether both teams score at least one goal."
          metrics={report.classification.btts}
          classLabels={{
            "0": "No",
            "1": "Yes",
          }}
        />
      </section>

      <section className="min-w-0 space-y-5">
        <SectionTitle
          title="Expected goals performance"
          description="Regression evaluation for predicted home and away goals."
        />

        <div className="grid min-w-0 grid-cols-1 lg:grid-cols-2 gap-4">
          <RegressionSection
            title="Home goals"
            metrics={report.regression.home_goals}
          />
          <RegressionSection
            title="Away goals"
            metrics={report.regression.away_goals}
          />
        </div>
      </section>

      <CalibrationDashboard rows={calibration} />

      <CompetitionDashboard
        rows={competitionRows}
        competitionNames={report.competitions}
      />

      <section className="card min-w-0 space-y-4 overflow-hidden">
        <SectionTitle
          title="Evaluation coverage"
          description="Competitions included in the historical test dataset."
        />

        <div className="flex flex-wrap gap-2">
          {report.competitions.map((competition) => (
            <span
              key={competition}
              className="badge max-w-full break-words bg-gray-800 px-3 py-2 text-gray-300"
            >
              {competition}
            </span>
          ))}
        </div>
      </section>

      <section className="card min-w-0 space-y-4 overflow-hidden">
        <SectionTitle
          title="Methodology and transparency"
          description="Details about the evaluation and its limitations."
        />

        <div className="grid min-w-0 grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
          <div className="min-w-0">
            <p className="text-gray-500">Evaluation type</p>
            <p className="mt-1 break-words text-white">
              {report.evaluation_type.replaceAll("_", " ")}
            </p>
          </div>

          <div className="min-w-0">
            <p className="text-gray-500">Model version</p>
            <p className="mt-1 break-words text-white">
              {report.model_version}
            </p>
          </div>

          <div className="min-w-0">
            <p className="text-gray-500">Test sample size</p>
            <p className="mt-1 break-words text-white">
              {report.test_rows.toLocaleString()} matches
            </p>
          </div>

          <div className="min-w-0">
            <p className="text-gray-500">Feature count</p>
            <p className="mt-1 text-white">
              {report.feature_count}
            </p>
          </div>
        </div>

        <div className="border-t border-gray-800 pt-4">
          <h3 className="mb-3 font-semibold">
            Known limitations
          </h3>

          <ul className="list-disc space-y-2 pl-5 text-sm text-gray-400">
            {report.limitations.map((limitation, index) => (
              <li key={index} className="break-words">
                {limitation}
              </li>
            ))}
          </ul>
        </div>
      </section>

      <p className="px-2 text-center text-xs text-gray-500">
        BetWise AI provides informational football analytics only.
        Historical performance does not guarantee future results.
        No betting profitability is measured or promised.
      </p>
    </div>
  );
}
