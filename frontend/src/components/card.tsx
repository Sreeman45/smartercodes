import { useState } from "react"

export interface ContentCardProps{
    content:string
    html:React.ReactNode
    percentage:number
}

export default function ContentCard({content,html,percentage}:ContentCardProps){
    const[viewHtml,setViewHtml]=useState(false)
    console.log(content)
    return(
        <div className="w-2/3 py-3 px-4 mx-auto my-2">
              <div className="flex justify-between  mb-2 mt-4">
                <h3 className="w-auto  gap-4 text-stone-800 font-sans font-semibold text-lg ">{content}</h3>
                <button>{percentage}%</button>
              </div>
            <button className="px-2 py-1 text-green-600 text-sm shadow mb-1 self-start cursor-pointer" onClick={()=>setViewHtml(!viewHtml)}>view html</button>
            {
                viewHtml &&
                <div className="bg-gray-300 text-gray-800 p-3 mx-auto">{html}
                    </div>
            }
        </div>
    )
}