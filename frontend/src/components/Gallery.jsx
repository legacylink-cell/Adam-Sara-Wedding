import React, { useState } from "react";
import { X } from "lucide-react";
import { gallery } from "../mock";
import useReveal from "../hooks/useReveal";

export default function Gallery() {
  const [ref, visible] = useReveal();
  const [active, setActive] = useState(null);

  return (
    <section id="gallery" className="py-24 md:py-32 px-6 bg-[#ECE3D4]">
      <div ref={ref} className={`max-w-[1200px] mx-auto reveal ${visible ? "is-visible" : ""}`}>
        <div className="text-center mb-14">
          <h2 className="font-serif-display text-[#9E2B25] text-[46px] md:text-[68px]">{gallery.title}</h2>
          <p className="mt-4 text-[#4a443d] max-w-xl mx-auto">{gallery.subtitle}</p>
        </div>

        <div className="columns-2 md:columns-3 lg:columns-4 gap-4 [column-fill:_balance]">
          {gallery.images.map((src, i) => (
            <button
              key={i}
              onClick={() => setActive(src)}
              className="img-zoom mb-4 block w-full overflow-hidden rounded-sm border-[5px] border-[#F4EFE6] shadow-md focus:outline-none group"
            >
              <img
                src={src}
                alt={`Memory ${i + 1}`}
                className="w-full object-cover"
                style={{ aspectRatio: i % 3 === 0 ? "3/4" : "1/1" }}
              />
            </button>
          ))}
        </div>
      </div>

      {/* Lightbox */}
      {active && (
        <div
          className="fixed inset-0 z-[60] bg-[#211E1A]/90 backdrop-blur-sm flex items-center justify-center p-4"
          onClick={() => setActive(null)}
        >
          <button
            className="absolute top-6 right-6 text-[#F4EFE6] hover:text-[#9E2B25] transition-colors"
            onClick={() => setActive(null)}
            aria-label="Close"
          >
            <X size={32} />
          </button>
          <img
            src={active}
            alt="Enlarged memory"
            className="max-h-[88vh] max-w-[92vw] object-contain border-[6px] border-[#F4EFE6] shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          />
        </div>
      )}
    </section>
  );
}
