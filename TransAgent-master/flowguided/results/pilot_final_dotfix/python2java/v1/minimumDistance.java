import java.util.ArrayList;
import java.util.Collections;
import javafx.util.Pair;
public static int minimumDistance(ArrayList<Pair<Integer, Integer>> points) {
  ArrayList<Integer> sx = new ArrayList<>(), sy = new ArrayList<>();
  
  for (Pair<Integer, Integer> p : points) {
    sx.add(p.getKey() - p.getValue());
    sy.add(p.getKey() + p.getValue());
  }
  
  Collections.sort(sx);
  Collections.sort(sy);
  
  int res = Integer.MAX_VALUE;
  
  for (Pair<Integer, Integer> p : points) {
    
    sx.remove(new Integer(p.getKey() - p.getValue()));
    sy.remove(new Integer(p.getKey() + p.getValue()));
    res = Math.min(res, Math.max(sx.get(sx.size() - 1) - sx.get(0), sy.get(sy.size() - 1) - sy.get(0)));
    sx.add(p.getKey() - p.getValue());
    sy.add(p.getKey() + p.getValue());
    
    Collections.sort(sx);
    Collections.sort(sy);
  }
  return res;
}
