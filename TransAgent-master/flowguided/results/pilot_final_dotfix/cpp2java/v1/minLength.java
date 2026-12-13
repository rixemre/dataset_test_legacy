import java.util.*;
    static int minLength(String s) {
        Stack<Character> st = new Stack<>();
        for (char c : s.toCharArray()) {
            
            st.push(c);
            
            int m = st.size();
            
            if (m >= 2) {
                
                if ((st.get(m - 2) == 'A' && st.get(m - 1) == 'B') ||
                    (st.get(m - 2) == 'C' && st.get(m - 1) == 'D')) {
                    
                    st.pop();
                    
                    st.pop();
                }
            }
        }
        
        return st.size();
    }
