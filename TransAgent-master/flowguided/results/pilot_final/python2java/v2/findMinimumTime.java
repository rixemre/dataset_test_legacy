import java.util.*;
    static int findMinimumTime(List<List<Integer>> tasks) {
        tasks.sort(Comparator.comparingInt(task -> task.get(1)));
        boolean[] run = new boolean[Collections.max(tasks, Comparator.comparingInt(task -> task.get(1))).get(1) + 1];
        int res = 0;

        for (List<Integer> task : tasks) {
            int start = task.get(0), end = task.get(1), duration = task.get(2);
            duration -= Arrays.stream(run, start, end + 1).filter(Boolean::booleanValue).count();
            res += Math.max(duration, 0);

            for (int j = end; j >= 0; j--) {
                if (duration <= 0) {
                    break;
                }
                if (!run[j]) {
                    run[j] = true;
                    duration--;
                }
            }
        }

        return res;
    }
