// Edit the source data. Each step contains left expression, relation, right expression, note.
const rectangle = (width,height) => {
  const w=width*52,h=height*52,x=(600-w)/2,y=(300-h)/2;
  return '<svg viewBox="0 0 600 300" role="img" aria-label="长方形">'+
    '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" stroke="var(--geo)" stroke-width="2" fill="var(--hlblue)" fill-opacity=".2"/>'+
    '<g font-size="26" text-anchor="middle" fill="var(--geo)"><text x="300" y="'+(y+h+35)+'">'+width+' cm</text>'+
    '<text x="'+(x-48)+'" y="159">'+height+' cm</text></g></svg>';
};
const area={heading:'（1）长方形的面积',drawing:rectangle(6,4),
 steps:[['S','=','6\\times4','长乘宽'],['','=','24\\,\\mathrm{cm}^2','']],answer:'24\\,\\mathrm{cm}^2'};
const sketches={
 A:{title:'错位相减：等比数列的有限求和',
 observation:['S=1+2+4+8','2S=2+4+8+16'],hint:'乘以公比后，中间三项相同。',
 steps:[['2S-S','=','16-1','两式相减'],['S','=','15','合并同类项']],answer:'15',
 method:'相邻项的比固定时，把整个和乘以公比，再将相同的项对齐相减。'},
 B:{...area,title:'面积公式：长方形的面积',hint:'每行有六个单位正方形，一共有四行。',
 method:'先统一长度单位，再用每行的单位正方形个数乘以行数，得到面积。'},
 C:{title:'量的辨析：长方形的面积与周长',parts:[area,
 {heading:'（2）长方形的周长',drawing:rectangle(6,4),steps:[['C','=','2(6+4)','两组对边'],['','=','20\\,\\mathrm{cm}','']],answer:'20\\,\\mathrm{cm}'}],
 method:'面积计算内部铺满的单位正方形个数，周长计算围成图形的各边长度之和。'}
};
