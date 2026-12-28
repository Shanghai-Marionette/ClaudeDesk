Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$u=[System.Windows.Automation.AutomationElement]
$cond=New-Object System.Windows.Automation.PropertyCondition($u::ControlTypeProperty,[System.Windows.Automation.ControlType]::Button)
function Find-ComposerBounds([long]$handle) {
 $r=$u::FromHandle([intptr]$handle)
 $frame=$r.Current.BoundingRectangle
 $items=$r.FindAll([System.Windows.Automation.TreeScope]::Descendants,$cond)
 for($i=$items.Count-1;$i -ge 0;$i--){
  $b=$items[$i]
  if($b.Current.Name -notmatch '^(Send( message)?|Stop( response| generating)?|发送(消息)?|停止(生成|回复)?)$'){continue}
  $p=$b
  for($j=0;$j -lt 4;$j++){
   $p=[System.Windows.Automation.TreeWalker]::ControlViewWalker.GetParent($p)
   if(!$p){break}
   $box=$p.Current.BoundingRectangle
   if($box.Width -gt 250 -and $box.Height -gt 40 -and $box.Height -lt $frame.Height*.7){
    return "$([int]($box.X+$box.Width/2)) $([int]$box.Bottom)"
   }
  }
 }
 return '-'
}
while($null -ne ($line=[Console]::ReadLine())){
 try{[Console]::WriteLine((Find-ComposerBounds ([long]$line)))}catch{[Console]::WriteLine('-')}
}
