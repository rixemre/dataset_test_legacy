import java.util.*;
    static int findMinimumTime(List<List<Integer>> tasks) {
        tasks.sort(Comparator.comparingInt(task -> task.get(1)));
        boolean[] run = new boolean[(tasks.get(tasks.size() - 1).get(1) + 1)];
        int res = 0;

        
        for (List<Integer> task : tasks) {
            int start = task.get(0);
            int end = task.get(1);
            int duration = task.get(2);

            
            duration -= sum(run, start, end);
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
