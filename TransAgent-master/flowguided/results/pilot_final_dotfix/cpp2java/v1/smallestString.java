public static String smallestString(int n, String s) {
  
  String answer = s;
  int odd = n%2;
  
  if(n == 1){
    
    return "-1";
  }
  
  for(int i = 0; i < (n/2); i ++){
    
    if(s.charAt(i) != 'a'){
      
      answer = answer.substring(0, i) + 'a' + answer.substring(i+1);
      return answer;
    }
  }
  
  answer = answer.substring(0, answer.length() - 1) + 'b';
  return answer;
}
