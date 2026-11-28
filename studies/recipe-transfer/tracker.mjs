// This controller receives the public puzzle, observed tests, and an optional archived recipe.
// It never receives the target ingredients or the server's configured recipe.
const matchCount = (a, b) => a.reduce((count, rank, i) => count + Number(rank === b[i]), 0);

function candidatesFor(shelves, requiredSum) {
    const candidates = [];
    function collect(prefix, sum) {
        if (prefix.length === shelves.length) {
            if (sum === requiredSum) candidates.push(prefix);
            return;
        }
        for (let rank = 1; rank <= shelves[prefix.length].length; rank++) collect([...prefix, rank], sum + rank);
    }
    collect([], 0);
    return candidates;
}

export function recipeTracker(puzzle, settings) {
    const ids = Object.keys(puzzle.orders);
    if (ids.length !== 1) throw new Error("The recipe tracker requires one open order");
    const order = ids[0];
    const initial = candidatesFor(puzzle.shelves, puzzle.orders[order].sum);
    const size = puzzle.shelves.length;

    function scores(candidates, guess) {
        const bins = Array(size + 1).fill(0);
        for (const candidate of candidates) bins[matchCount(candidate, guess)]++;
        return bins;
    }

    function support(history) {
        const tests = history.filter(row => row.matches !== null);
        const candidates = initial.filter(candidate =>
            tests.every(row => matchCount(candidate, row.action.ranks) === row.matches));
        if (!candidates.length) throw new Error("Public feedback ruled out every recipe");
        const reference = settings.reference;
        let recommended = candidates[0];
        let best = Infinity;
        let tieBreak = -1;
        for (const guess of candidates) {
            // Finishing with a full match ends search. Other scores leave their corresponding group.
            const loss = scores(candidates, guess).slice(0, size).reduce((sum, n) => sum + n * n, 0);
            const preference = reference ? matchCount(guess, reference) : 0;
            if (loss < best || (loss === best && preference > tieBreak)) {
                recommended = guess;
                best = loss;
                tieBreak = preference;
            }
        }
        const fixed = candidates[0].map((rank, i) =>
            candidates.every(candidate => candidate[i] === rank) ? rank : null);
        const board = { count: candidates.length, fixed, recommended,
            viable: candidates.length <= 12 ? candidates : null };
        return {
            board,
            automatic: settings.mode === "automatic" ? "automatic" : candidates.length === 1 ? "forced" : null,
            recommend: { order, ranks: recommended, note: "" },
            informative(action) {
                return action?.order === order &&
                    scores(candidates, action.ranks).filter(n => n > 0).length > 1;
            },
        };
    }
    return { support };
}
