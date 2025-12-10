import { HTMLAttributes, forwardRef } from "react";
import { cn } from "@/lib/utils";

interface CardProps extends HTMLAttributes<HTMLDivElement> {
    hoverEffect?: boolean;
}

const Card = forwardRef<HTMLDivElement, CardProps>(
    ({ className, hoverEffect = true, ...props }, ref) => {
        return (
            <div
                ref={ref}
                className={cn(
                    "bg-white border border-slate-200 rounded-2xl shadow-sm p-6 transition-all duration-300",
                    hoverEffect && "hover:-translate-y-1 hover:border-brand-500 hover:shadow-md",
                    className
                )}
                {...props}
            />
        );
    }
);

Card.displayName = "Card";

export { Card };
